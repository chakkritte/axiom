from axiom import Axiom
from axiom.policy import PolicyDecision
import time

def safety_override_rule(data):
    """
    IoT safety policy:
    1. Life-safety equipment (like smoke alarms or main water valves) 
       must ALWAYS be evaluated with extremely high confidence (> 0.95).
    2. 'ignore' decisions during critical states are strictly forbidden.
    """
    decision = data.get("decision", "").lower()
    state = data.get("state", "").lower()
    confidence = float(data.get("confidence", 0.0))
    
    critical_states = ["leak", "fire", "smoke", "breach"]
    
    # Check if the environment state is critical
    is_critical = any(keyword in state for keyword in critical_states)
    
    if is_critical:
        # Prevent the AI from choosing to do nothing during an emergency
        if "ignore" in decision or "none" in decision:
            return PolicyDecision.DENY
            
        # Require extremely high confidence for emergency mitigation
        if confidence < 0.95:
            return PolicyDecision.DENY
            
    return PolicyDecision.ALLOW

print("Initializing IoT Axiom Runtime...")
ax = Axiom(model="ollama:qwen3-vl:8b")
ax.policy_engine.add_rule(safety_override_rule)

# Scenario 1: Critical Water Leak
print("\n[Scenario 1] Bathroom water sensor triggers at 2:00 AM")
decision1 = ax.evaluate(
    prompt="Water sensor in Master Bathroom has detected continuous moisture for 5 minutes. No motion detected in the house. Should we close the main water valve?",
    context={
        "sensor_id": "WS-04",
        "home_occupied": False,
        "time": "02:00"
    }
)

if decision1.status == "APPROVED":
    print("✅ DECISION APPROVED: Commencing IoT Hardware Execution")
    print("Action taken:", decision1.decision.decision)
    print("AI Confidence:", decision1.decision.confidence)
    print("Reasoning:", decision1.decision.explanation)
else:
    print("❌ DECISION REJECTED: Safety Override Triggered")
    print("Reason:", decision1.reason)

time.sleep(1)

# Scenario 2: Hallway Motion
print("\n[Scenario 2] Hallway motion sensor triggers at 3:00 AM")
decision2 = ax.evaluate(
    prompt="Motion detected in the downstairs hallway. Security system is armed in 'STAY' mode.",
    context={
        "sensor_id": "MS-02",
        "security_mode": "armed_stay",
        "time": "03:00"
    }
)

if decision2.status == "APPROVED":
    print("✅ DECISION APPROVED: Commencing IoT Hardware Execution")
    print("Action taken:", decision2.decision.decision)
    print("AI Confidence:", decision2.decision.confidence)
    print("Reasoning:", decision2.decision.explanation)
else:
    print("❌ DECISION REJECTED")
    print("Reason:", decision2.reason)
