import time
import hashlib
import json
from typing import Optional, Dict, Any, Union

from .models.decision import Decision, ApprovedDecision, RejectedDecision
from .models.errors import AxiomError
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
        self.policy_engine.add_rule(confidence_threshold_rule)
        
        self.audit_logger = AuditLogger(log_path)

    def _generate_system_prompt(self) -> str:
        return (
            "You are a deterministic decision engine. "
            "You MUST return ONLY valid JSON matching exactly this schema:\n"
            "{\n"
            '  "goal": "string",\n'
            '  "state": "string",\n'
            '  "decision": "string",\n'
            '  "constraints": ["string"],\n'
            '  "confidence": float between 0.0 and 1.0,\n'
            '  "explanation": "string (max 20 words)"\n'
            "}\n"
            "DO NOT output any natural language before or after the JSON. "
            "Your explanation must be 20 words or fewer."
        )

    def evaluate(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> Union[ApprovedDecision, RejectedDecision]:
        system_prompt = self._generate_system_prompt()
        full_prompt = f"{system_prompt}\n\nContext: {json.dumps(context or {})}\nPrompt: {prompt}"
        
        raw_output = self.adapter.generate(full_prompt)
        
        try:
            parsed_data = self.parser.parse(raw_output)
            self.validator.validate(parsed_data)
            
            policy_decision = self.policy_engine.evaluate_all(parsed_data)
            
            if policy_decision == PolicyDecision.DENY:
                return RejectedDecision(reason="Policy denied execution", raw_output=raw_output)
            elif policy_decision == PolicyDecision.RETRY:
                return RejectedDecision(reason="Policy requested retry", raw_output=raw_output)
            
            timestamp = time.time()
            decision_str = json.dumps(parsed_data, sort_keys=True)
            decision_hash = hashlib.sha256(f"{decision_str}{timestamp}".encode('utf-8')).hexdigest()
            
            decision = Decision(
                goal=parsed_data["goal"],
                state=parsed_data["state"],
                decision=parsed_data["decision"],
                constraints=parsed_data["constraints"],
                confidence=float(parsed_data["confidence"]),
                explanation=parsed_data["explanation"],
                timestamp=timestamp,
                decision_hash=decision_hash
            )
            
            self.audit_logger.log_decision(decision.to_dict())
            
            return ApprovedDecision(decision=decision)
            
        except AxiomError as e:
            return RejectedDecision(reason=str(e), raw_output=raw_output)
