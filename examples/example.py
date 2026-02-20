from axiom import Axiom

ax = Axiom(model="ollama:qwen3-vl:8b")

decision = ax.evaluate(prompt="Market volatility is high. Should we open a new position?")

print(decision.status)
