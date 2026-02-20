import unittest
from dataclasses import dataclass
from axiom.validator import SchemaValidator
from axiom.models.errors import SchemaValidationError
from typing import List

@dataclass
class CustomContract:
    status: str
    temperature: float
    flags: List[str]

class TestValidatorDynamic(unittest.TestCase):
    def setUp(self):
        self.validator = SchemaValidator()
        self.valid_data = {
            "status": "critical",
            "temperature": 99.5,
            "flags": ["overheating", "high_pressure"]
        }

    def test_valid_custom_data(self):
        self.validator.validate(self.valid_data, CustomContract)

    def test_missing_field(self):
        del self.valid_data["status"]
        with self.assertRaises(SchemaValidationError):
            self.validator.validate(self.valid_data, CustomContract)

    def test_invalid_type_list(self):
        self.valid_data["flags"] = "not a list"
        with self.assertRaises(SchemaValidationError):
            self.validator.validate(self.valid_data, CustomContract)

    def test_invalid_type_float(self):
        self.valid_data["temperature"] = "hot"
        with self.assertRaises(SchemaValidationError):
            self.validator.validate(self.valid_data, CustomContract)

if __name__ == "__main__":
    unittest.main()
