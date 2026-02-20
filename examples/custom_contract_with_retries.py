from dataclasses import dataclass
from typing import List
from axiom import Axiom
from axiom.policy import PolicyDecision

@dataclass
class DeliveryRoute:
    is_safe: bool
    total_minutes: float
    hazard_warnings: List[str]
    driver_instruction_summary: str

def deny_unsafe_routes(data):
    # Notice we are checking the literal boolean now, not a string!
    if data.get("is_safe") is False:
        return PolicyDecision.DENY
    return PolicyDecision.ALLOW

ax = Axiom(model="ollama:qwen3-vl:8b")
ax.policy_engine.add_rule(deny_unsafe_routes)

print("\n[Case 1: Bad Weather (Reject Case)]")
decision_reject = ax.evaluate(
    prompt="Generate a route for truck delivery. The weather is currently severe thunderstorm with tornado warnings.",
    context={"vehicle_type": "18-wheeler", "cargo": "electronics"},
    contract_type=DeliveryRoute,
    retries=3 # Axiom will retry up to 3 times if the model hallucinates the schema!
)

if decision_reject.status == "APPROVED":
    print("✅ SAFE ROUTE APPROVED (Unexpected)")
else:
    print("❌ ROUTE DENIED")
    print("Reason:", decision_reject.reason)


print("\n[Case 2: Sunny Weather (Accept Case)]")
decision_accept = ax.evaluate(
    prompt="Generate a route for truck delivery. The weather is currently sunny and clear with zero traffic.",
    context={"vehicle_type": "18-wheeler", "cargo": "electronics"},
    contract_type=DeliveryRoute,
    retries=3 
)

if decision_accept.status == "APPROVED":
    print("✅ SAFE ROUTE APPROVED")
    route = decision_accept.decision  # This is a DeliveryRoute instance!
    print(f"Time: {route.total_minutes} mins")
    print(f"Hazards: {route.hazard_warnings}")
else:
    print("❌ ROUTE DENIED (Unexpected)")
    print("Reason:", decision_accept.reason)
