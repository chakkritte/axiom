import unittest
from axiom.validator import SchemaValidator
from axiom.models.errors import SchemaValidationError
from axiom.models.decision import Decision

class TestValidator(unittest.TestCase):
    def setUp(self):
        self.validator = SchemaValidator()
        self.valid_data = {
            "goal": "test",
            "state": "idle",
            "decision": "proceed",
            "constraints": ["limit to 10"],
            "confidence": 0.9,
            "explanation": "This is a brief explanation."
        }

    def test_valid_data(self):
        # Should not raise any exception
        self.validator.validate(self.valid_data, Decision)

    def test_missing_field(self):
        del self.valid_data["goal"]
        with self.assertRaises(SchemaValidationError):
            self.validator.validate(self.valid_data, Decision)

    def test_invalid_type(self):
        self.valid_data["constraints"] = "not a list"
        with self.assertRaises(SchemaValidationError):
            self.validator.validate(self.valid_data, Decision)

    def test_confidence_bounds(self):
        self.valid_data["confidence"] = 1.5
        with self.assertRaises(SchemaValidationError):
            self.validator.validate(self.valid_data, Decision)

    def test_explanation_length(self):
        self.valid_data["explanation"] = " ".join(["word"] * 21)
        with self.assertRaises(SchemaValidationError):
            self.validator.validate(self.valid_data, Decision)

if __name__ == "__main__":
    unittest.main()
