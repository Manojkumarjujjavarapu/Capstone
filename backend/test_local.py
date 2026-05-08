import asyncio
from database import connect_to_mongo
from agents.ml_expert_agent import analyze_ml

async def run():
    await connect_to_mongo()
    res = await analyze_ml('predict demand for global_baseline')
    print(res)

asyncio.run(run())
