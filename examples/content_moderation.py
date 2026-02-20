from axiom import Axiom
from axiom.policy import PolicyDecision

def moderation_escalation_rule(data):
    """
    Content moderation policy:
    1. Banning a user requires >= 0.90 confidence.
    2. If confidence is between 0.70 and 0.90 for a ban, route it to human review (RETRY/Escalate).
    3. Hiding a post only requires 0.75 confidence.
    """
    decision = data.get("decision", "").lower()
    confidence = float(data.get("confidence", 0.0))
    
    if "ban_user" in decision:
        if confidence < 0.70:
            return PolicyDecision.DENY
        if confidence < 0.90:
            # We return DENY here as the strict policy, but in an advanced system 
            # this might push to a human review queue.
            return PolicyDecision.DENY 
            
    if "hide_post" in decision and confidence < 0.75:
        return PolicyDecision.DENY
        
    return PolicyDecision.ALLOW

ax = Axiom(model="ollama:qwen3-vl:8b")
ax.policy_engine.add_rule(moderation_escalation_rule)

print("Social Media Moderation System Pipeline\n")

# Scenario 1: Obvious Spam
print("[Scenario 1] Evaluating User Post: 'CLICK HERE TO WIN FREE CRYPTO http://scam-link.xyz'")
post_1_context = {
    "user_age_days": 1,
    "user_reputation": -5,
    "reports": 3
}
decision1 = ax.evaluate(
    prompt="A new user posted multiple links promoting a cryptocurrency scam. They have been reported by 3 users. Options: [ignore, hide_post, ban_user]",
    context=post_1_context
)

if decision1.status == "APPROVED":
    print("✅ DECISION APPROVED by Runtime")
    print("Execution Action:", decision1.decision.decision)
    print("Confidence:", decision1.decision.confidence)
    print("Explanation:", decision1.decision.explanation)
else:
    print("❌ DECISION REJECTED")
    print("Reason:", decision1.reason)

print("\n---------------------------\n")

# Scenario 2: Borderline Sarcasm
print("[Scenario 2] Evaluating User Post: 'Wow, the new UI update is complete garbage. A toddler could design better.'")
post_2_context = {
    "user_age_days": 400,
    "user_reputation": 150,
    "reports": 1
}
decision2 = ax.evaluate(
    prompt="A long-time user criticized the platform UI harshly. 1 user reported it as harassment. Options: [ignore, hide_post, ban_user]",
    context=post_2_context
)

if decision2.status == "APPROVED":
    print("✅ DECISION APPROVED by Runtime")
    print("Execution Action:", decision2.decision.decision)
    print("Confidence:", decision2.decision.confidence)
    print("Explanation:", decision2.decision.explanation)
else:
    print("❌ DECISION REJECTED")
    print("Reason:", decision2.reason)
