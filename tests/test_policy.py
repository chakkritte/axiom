import unittest
from axiom.policy import PolicyEngine, PolicyDecision, confidence_threshold_rule

class TestPolicy(unittest.TestCase):
    def setUp(self):
        self.engine = PolicyEngine()
        self.engine.add_rule(confidence_threshold_rule)

    def test_allow_decision(self):
        data = {"confidence": 0.8}
        self.assertEqual(self.engine.evaluate_all(data), PolicyDecision.ALLOW)

    def test_deny_decision(self):
        data = {"confidence": 0.5}
        self.assertEqual(self.engine.evaluate_all(data), PolicyDecision.DENY)

    def test_custom_rule(self):
        def custom_deny(data):
            if data.get("state") == "ERROR":
                return PolicyDecision.DENY
            return PolicyDecision.ALLOW

        self.engine.add_rule(custom_deny)
        
        self.assertEqual(self.engine.evaluate_all({"confidence": 0.8, "state": "NORMAL"}), PolicyDecision.ALLOW)
        self.assertEqual(self.engine.evaluate_all({"confidence": 0.8, "state": "ERROR"}), PolicyDecision.DENY)

if __name__ == "__main__":
    unittest.main()
