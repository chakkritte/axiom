from typing import Dict, Any
from enum import Enum

class PolicyDecision(Enum):
    ALLOW = "ALLOW"
    DENY = "DENY"
    RETRY = "RETRY"

class PolicyEngine:
    def __init__(self):
        self.rules = []

    def add_rule(self, rule_fn):
        self.rules.append(rule_fn)

    def evaluate_all(self, data: Dict[str, Any]) -> PolicyDecision:
        for rule in self.rules:
            decision = rule(data)
            if decision == PolicyDecision.DENY:
                return PolicyDecision.DENY
            if decision == PolicyDecision.RETRY:
                return PolicyDecision.RETRY
        return PolicyDecision.ALLOW

def confidence_threshold_rule(data: Dict[str, Any]) -> PolicyDecision:
    if "confidence" in data:
        if float(data["confidence"]) < 0.7:
            return PolicyDecision.DENY
    return PolicyDecision.ALLOW
