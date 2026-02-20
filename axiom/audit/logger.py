import json
import fcntl

class AuditLogger:
    def __init__(self, log_path: str = "axiom_audit.jsonl"):
        self.log_path = log_path

    def log_decision(self, decision_dict: dict):
        with open(self.log_path, "a") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            try:
                f.write(json.dumps(decision_dict) + "\n")
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)
