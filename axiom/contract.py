import json
from .models.errors import ContractParseError

class ContractParser:
    @staticmethod
    def parse(raw_text: str) -> dict:
        try:
            start = raw_text.find('{')
            end = raw_text.rfind('}')
            if start == -1 or end == -1:
                raise ContractParseError("No JSON object found in model output")
            
            clean_text = raw_text[start:end+1]
            return json.loads(clean_text)
        except json.JSONDecodeError as e:
            raise ContractParseError(f"Failed to parse JSON: {e}")
