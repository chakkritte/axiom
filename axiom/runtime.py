import time
import hashlib
import json
import inspect
from typing import Optional, Dict, Any, Union, Type, get_origin, get_args

from .models.decision import Decision, ApprovedDecision, RejectedDecision
from .models.errors import AxiomError, ContractParseError, SchemaValidationError
from .adapters.ollama import OllamaAdapter
from .contract import ContractParser
from .validator import SchemaValidator
from .policy import PolicyEngine, PolicyDecision, confidence_threshold_rule
from .audit.logger import AuditLogger

class Axiom:
    def __init__(self, model: str, log_path: str = "axiom_audit.jsonl"):
        self.model_name = model
        
        if model.startswith("ollama:"):
            self.adapter = OllamaAdapter(model)
        else:
            raise NotImplementedError(f"Adapter for model '{model}' is not implemented yet.")
            
        self.parser = ContractParser()
        self.validator = SchemaValidator()
        self.policy_engine = PolicyEngine()
        self.audit_logger = AuditLogger(log_path)
        
        # Default policy for backward compatibility
        self.policy_engine.add_rule(confidence_threshold_rule)

    def _generate_json_schema(self, contract_type: Type) -> str:
        """Dynamically generate a JSON schema string from a Python dataclass."""
        schema = "{\n"
        type_hints = inspect.get_annotations(contract_type)
        
        for field, ftype in type_hints.items():
            origin = get_origin(ftype)
            if origin is list:
                args = get_args(ftype)
                item_type = args[0].__name__ if args else "any"
                schema += f'  "{field}": [{item_type}],\n'
            elif ftype == float:
                schema += f'  "{field}": float,\n'
            else:
                schema += f'  "{field}": "{ftype.__name__}",\n'
                
        schema = schema.rstrip(",\n") + "\n}"
        return schema

    def _generate_system_prompt(self, contract_type: Type) -> str:
        base = (
            "You are a deterministic decision engine. "
            "You MUST return ONLY valid JSON matching exactly this schema:\n"
        )
        
        if contract_type.__name__ == "Decision":
           schema = (
                "{\n"
                '  "goal": "string",\n'
                '  "state": "string",\n'
                '  "decision": "string",\n'
                '  "constraints": ["string"],\n'
                '  "confidence": float between 0.0 and 1.0,\n'
                '  "explanation": "string (max 20 words)"\n'
                "}\n"
            )
        else:
           schema = self._generate_json_schema(contract_type)
           
        suffix = (
            "DO NOT output any natural language before or after the JSON. "
            "Ensure all strings are properly escaped."
        )
        return f"{base}{schema}\n{suffix}"

    def evaluate(
        self, 
        prompt: str, 
        context: Optional[Dict[str, Any]] = None, 
        contract_type: Type = Decision,
        retries: int = 2
    ) -> Union[ApprovedDecision, RejectedDecision]:
        
        system_prompt = self._generate_system_prompt(contract_type)
        feedback_loop = ""
        current_attempt = 1
        
        while current_attempt <= retries + 1:
            full_prompt = f"{system_prompt}\n\nContext: {json.dumps(context or {})}\nPrompt: {prompt}"
            
            if feedback_loop:
                full_prompt += f"\n\nCRITICAL FIX REQUIRED:\n{feedback_loop}\nRewrite your response perfectly matching the JSON schema."
                
            raw_output = self.adapter.generate(full_prompt)
            
            try:
                parsed_data = self.parser.parse(raw_output)
                self.validator.validate(parsed_data, contract_type)
                
                policy_decision = self.policy_engine.evaluate_all(parsed_data)
                
                if policy_decision == PolicyDecision.DENY:
                    return RejectedDecision(reason="Policy denied execution", raw_output=raw_output)
                elif policy_decision == PolicyDecision.RETRY:
                    feedback_loop = "The policy engine requested a retry based on your previous decision."
                    current_attempt += 1
                    continue
                
                timestamp = time.time()
                decision_str = json.dumps(parsed_data, sort_keys=True)
                decision_hash = hashlib.sha256(f"{decision_str}{timestamp}".encode('utf-8')).hexdigest()
                
                # Check mapping for standard models vs custom
                if contract_type.__name__ == "Decision":
                    decision_obj = contract_type(
                        goal=parsed_data["goal"],
                        state=parsed_data["state"],
                        decision=parsed_data["decision"],
                        constraints=parsed_data["constraints"],
                        confidence=float(parsed_data["confidence"]),
                        explanation=parsed_data["explanation"],
                        timestamp=timestamp,
                        decision_hash=decision_hash
                    )
                else:
                    # Dynamically instantiate custom contract, injecting auth fields
                    kwargs = {k: v for k, v in parsed_data.items() if k in inspect.signature(contract_type).parameters}
                    if "timestamp" in inspect.signature(contract_type).parameters:
                        kwargs["timestamp"] = timestamp
                    if "decision_hash" in inspect.signature(contract_type).parameters:
                        kwargs["decision_hash"] = decision_hash
                    
                    decision_obj = contract_type(**kwargs)
                
                # We save all decision dicts uniformly
                audit_dict = parsed_data.copy()
                audit_dict["timestamp"] = timestamp
                audit_dict["decision_hash"] = decision_hash
                audit_dict["contract_type"] = contract_type.__name__
                
                self.audit_logger.log_decision(audit_dict)
                
                return ApprovedDecision(decision=decision_obj)
                
            except (ContractParseError, SchemaValidationError) as e:
                if current_attempt <= retries:
                    feedback_loop = f"Your previous output threw an error: {str(e)}"
                    current_attempt += 1
                else:
                    return RejectedDecision(reason=f"Failed after {retries} retries. Final error: {str(e)}", raw_output=raw_output)
            except AxiomError as e:
                return RejectedDecision(reason=str(e), raw_output=raw_output)
                
        return RejectedDecision(reason="Max retries reached", raw_output="")

    async def evaluate_async(
        self, 
        prompt: str, 
        context: Optional[Dict[str, Any]] = None, 
        contract_type: Type = Decision,
        retries: int = 2
    ) -> Union[ApprovedDecision, RejectedDecision]:
        
        system_prompt = self._generate_system_prompt(contract_type)
        feedback_loop = ""
        current_attempt = 1
        
        while current_attempt <= retries + 1:
            full_prompt = f"{system_prompt}\n\nContext: {json.dumps(context or {})}\nPrompt: {prompt}"
            
            if feedback_loop:
                full_prompt += f"\n\nCRITICAL FIX REQUIRED:\n{feedback_loop}\nRewrite your response perfectly matching the JSON schema."
                
            raw_output = await self.adapter.generate_async(full_prompt)
            
            try:
                parsed_data = self.parser.parse(raw_output)
                self.validator.validate(parsed_data, contract_type)
                
                policy_decision = self.policy_engine.evaluate_all(parsed_data)
                
                if policy_decision == PolicyDecision.DENY:
                    return RejectedDecision(reason="Policy denied execution", raw_output=raw_output)
                elif policy_decision == PolicyDecision.RETRY:
                    feedback_loop = "The policy engine requested a retry based on your previous decision."
                    current_attempt += 1
                    continue
                
                timestamp = time.time()
                decision_str = json.dumps(parsed_data, sort_keys=True)
                decision_hash = hashlib.sha256(f"{decision_str}{timestamp}".encode('utf-8')).hexdigest()
                
                if contract_type.__name__ == "Decision":
                    decision_obj = contract_type(
                        goal=parsed_data["goal"],
                        state=parsed_data["state"],
                        decision=parsed_data["decision"],
                        constraints=parsed_data["constraints"],
                        confidence=float(parsed_data["confidence"]),
                        explanation=parsed_data["explanation"],
                        timestamp=timestamp,
                        decision_hash=decision_hash
                    )
                else:
                    kwargs = {k: v for k, v in parsed_data.items() if k in inspect.signature(contract_type).parameters}
                    if "timestamp" in inspect.signature(contract_type).parameters:
                        kwargs["timestamp"] = timestamp
                    if "decision_hash" in inspect.signature(contract_type).parameters:
                        kwargs["decision_hash"] = decision_hash
                    
                    decision_obj = contract_type(**kwargs)
                
                audit_dict = parsed_data.copy()
                audit_dict["timestamp"] = timestamp
                audit_dict["decision_hash"] = decision_hash
                audit_dict["contract_type"] = contract_type.__name__
                
                # In true async environments, file IO should ideally also be async, 
                # but to maintain zero dependencies without extra complexity, we wrap it in an executor thread.
                import asyncio
                await asyncio.to_thread(self.audit_logger.log_decision, audit_dict)
                
                return ApprovedDecision(decision=decision_obj)
                
            except (ContractParseError, SchemaValidationError) as e:
                if current_attempt <= retries:
                    feedback_loop = f"Your previous output threw an error: {str(e)}"
                    current_attempt += 1
                else:
                    return RejectedDecision(reason=f"Failed after {retries} retries. Final error: {str(e)}", raw_output=raw_output)
            except AxiomError as e:
                return RejectedDecision(reason=str(e), raw_output=raw_output)
                
        return RejectedDecision(reason="Max retries reached", raw_output="")
