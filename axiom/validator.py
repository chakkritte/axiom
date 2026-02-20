from typing import Any, Dict
from .models.errors import SchemaValidationError

class SchemaValidator:
    @staticmethod
    def validate(data: Dict[str, Any]) -> None:
        required_fields = {
            "goal": str,
            "state": str,
            "decision": str,
            "constraints": list,
            "confidence": (float, int),
            "explanation": str
        }

        for field, expected_type in required_fields.items():
            if field not in data:
                raise SchemaValidationError(f"Missing required field: {field}")
            if not isinstance(data[field], expected_type):
                raise SchemaValidationError(f"Field '{field}' has incorrect type. Expected {expected_type}")

        for constraint in data["constraints"]:
            if not isinstance(constraint, str):
                raise SchemaValidationError(f"Constraint '{constraint}' must be a string")
        
        try:
            confidence = float(data["confidence"])
            if not (0.0 <= confidence <= 1.0):
                raise SchemaValidationError(f"Confidence {confidence} out of bounds (0.0-1.0)")
        except ValueError:
            raise SchemaValidationError("Confidence could not be converted to float")
            
        explanation = data["explanation"]
        if len(explanation.split()) > 20:
            raise SchemaValidationError("Explanation exceeds maximum length of 20 words")
