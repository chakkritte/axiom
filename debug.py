import sys
import os
sys.path.insert(0, os.path.abspath('.'))
from axiom import Axiom
ax = Axiom(model="ollama:qwen3-vl:8b")
decision = ax.evaluate(prompt="Market volatility is high. Should we open a new position?")
print(decision.status)
if decision.status == "REJECTED":
    print("Reason:", decision.reason)
    print("Raw output:", decision.raw_output)
else:
    print(decision.decision.to_dict())
