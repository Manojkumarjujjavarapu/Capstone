import asyncio
import sys
import os

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend"))
from backend.agents.ml_expert_agent import analyze_ml
from backend.database import connect_to_mongo

async def run_test():
    try:
        await connect_to_mongo()
        print("Testing ML Forecast...")
        result = await analyze_ml("predict demand for global_baseline")
        print("Forecast Result:", result)
        print("SUCCESS")
    except Exception as e:
        print(f"ML FAILED: {e}")

if __name__ == "__main__":
    asyncio.run(run_test())
