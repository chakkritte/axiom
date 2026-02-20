from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)
class Decision:
    goal: str
    state: str
    decision: str
    constraints: List[str]
    confidence: float
    explanation: str
    timestamp: float
    decision_hash: str

    def to_dict(self):
        return {
            "goal": self.goal,
            "state": self.state,
            "decision": self.decision,
            "constraints": self.constraints,
            "confidence": self.confidence,
            "explanation": self.explanation,
            "timestamp": self.timestamp,
            "decision_hash": self.decision_hash
        }

@dataclass(frozen=True)
class ApprovedDecision:
    decision: Decision
    
    @property
    def status(self) -> str:
        return "APPROVED"

@dataclass(frozen=True)
class RejectedDecision:
    reason: str
    raw_output: str
    
    @property
    def status(self) -> str:
        return "REJECTED"
