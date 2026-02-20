from typing import Any, Dict, Type, get_origin, get_args
import inspect
from .models.errors import SchemaValidationError

class SchemaValidator:
    @staticmethod
    def _validate_type(value: Any, expected_type: Any, field_name: str) -> None:
        origin = get_origin(expected_type)
        args = get_args(expected_type)

        if origin is list or origin is set:
            if not isinstance(value, origin):
                raise SchemaValidationError(f"Field '{field_name}' must be of type {origin.__name__}")
            if args:
                item_type = args[0]
                for i, item in enumerate(value):
                    if not isinstance(item, item_type):
                        raise SchemaValidationError(f"Item at index {i} in '{field_name}' must be of type {item_type.__name__}")
        elif origin is dict:
            if not isinstance(value, dict):
                raise SchemaValidationError(f"Field '{field_name}' must be a dictionary")
            if args:
                key_type, val_type = args
                for k, v in value.items():
                    if not isinstance(k, key_type):
                        raise SchemaValidationError(f"Key '{k}' in '{field_name}' must be of type {key_type.__name__}")
                    if not isinstance(v, val_type):
                        raise SchemaValidationError(f"Value for key '{k}' in '{field_name}' must be of type {val_type.__name__}")
        else:
            if expected_type == float:
                # Allow ints for floats
                if not isinstance(value, (float, int)):
                    raise SchemaValidationError(f"Field '{field_name}' has incorrect type. Expected float")
            else:
                 if not isinstance(value, expected_type):
                    raise SchemaValidationError(f"Field '{field_name}' has incorrect type. Expected {expected_type.__name__}")

    @staticmethod
    def validate(data: Dict[str, Any], dataclass_type: Type) -> None:
        from dataclasses import is_dataclass
        if not is_dataclass(dataclass_type):
            raise SchemaValidationError(f"Provided type {dataclass_type} is not a dataclass")

        type_hints = inspect.get_annotations(dataclass_type)
        
        system_fields = {"timestamp", "decision_hash"}
        
        for field_name, expected_type in type_hints.items():
            if field_name in system_fields:
                continue
                
            if field_name not in data:
                raise SchemaValidationError(f"Missing required field: {field_name}")
            
            SchemaValidator._validate_type(data[field_name], expected_type, field_name)
        
        # Backward compatibility for the original Decision model requirements
        if dataclass_type.__name__ == "Decision":
            try:
                confidence = float(data["confidence"])
                if not (0.0 <= confidence <= 1.0):
                    raise SchemaValidationError(f"Confidence {confidence} out of bounds (0.0-1.0)")
            except (ValueError, KeyError):
                pass # Handled by type check
                
            explanation = data.get("explanation", "")
            if len(explanation.split()) > 20:
                raise SchemaValidationError("Explanation exceeds maximum length of 20 words")
