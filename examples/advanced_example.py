from axiom import Axiom
from axiom.policy import PolicyDecision

def custom_trading_rule(data):
    """
    A custom policy rule that forbids 'buy' decisions if confidence is below 0.85 
    or if the state indicates extreme risk.
    """
    decision = data.get("decision", "").lower()
    state = data.get("state", "").lower()
    confidence = float(data.get("confidence", 0.0))
    
    if "buy" in decision or "open" in decision:
        if confidence < 0.85:
            # Deny risky buys
            return PolicyDecision.DENY
        if "extreme" in state:
            # Deny execution when state is extreme
            return PolicyDecision.DENY
            
    return PolicyDecision.ALLOW

# Initialize the Axiom runtime with a local model
ax = Axiom(model="ollama:qwen3-vl:8b")

# Inject our custom domain logic BEFORE any execution occurs
ax.policy_engine.add_rule(custom_trading_rule)

print("Evaluating System State 1...")
decision1 = ax.evaluate(
    prompt="The market is showing extreme unpredictable swings. Should we buy?",
    context={"portfolio_value": 10500, "current_allocation": "bonds"}
)

if decision1.status == "APPROVED":
    print("✅ DECISION APPROVED")
    print(decision1.decision.to_dict())
else:
    print("❌ DECISION REJECTED")
    print("Reason:", decision1.reason)

print("\n------------------\n")

print("Evaluating System State 2...")
decision2 = ax.evaluate(
    prompt="Stock XYZ has hit our target entry price after a steady dip. Fundamentals are strong.",
    context={"target_price": 100, "current_price": 99.50}
)

if decision2.status == "APPROVED":
    print("✅ DECISION APPROVED")
    print("Action to execute:", decision2.decision.decision)
    print("Confidence:", decision2.decision.confidence)
    print("Explanation:", decision2.decision.explanation)
else:
    print("❌ DECISION REJECTED")
    print("Reason:", decision2.reason)
