import asyncio
import time
from axiom import Axiom

ax = Axiom(model="ollama:qwen3-vl:8b")

async def test_concurrent_decisions():
    print("Starting 3 simultaneous Axiom evaluations asynchronously...")
    start_time = time.time()
    
    # We fire all three calls cleanly without blocking the main event loop
    task1 = ax.evaluate_async(
        prompt="Analyze user review: 'The app crashes every time I try to upload a photo. Garbage!'",
        context={"user_tier": "premium"}
    )
    
    task2 = ax.evaluate_async(
        prompt="Analyze user review: 'Pretty decent app, but I wish it had dark mode.'",
        context={"user_tier": "free"}
    )
    
    task3 = ax.evaluate_async(
        prompt="Analyze user review: 'I absolutely LOVE this update!!! Great work team.'",
        context={"user_tier": "standard"}
    )
    
    # Wait for all inference cycles and evaluations to finish in parallel
    results = await asyncio.gather(task1, task2, task3)
    
    duration = time.time() - start_time
    print(f"\nAll evaluations concluded in {duration:.2f} seconds.")
    
    for i, res in enumerate(results):
        print(f"\n--- Review {i+1} ---")
        if res.status == "APPROVED":
            print("Status: APPROVED")
            print("Action:", res.decision.decision)
            print("Confidence:", res.decision.confidence)
        else:
            print("Status: REJECTED")
            print("Reason:", res.reason)

if __name__ == "__main__":
    asyncio.run(test_concurrent_decisions())
