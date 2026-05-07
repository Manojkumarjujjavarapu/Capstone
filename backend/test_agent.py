import asyncio
from database import connect_to_mongo, close_mongo_connection
from agents.ml_expert_agent import analyze_ml

async def test():
    await connect_to_mongo()
    try:
        res = await analyze_ml("forecast")
        print("Success:", res)
    finally:
        await close_mongo_connection()

asyncio.run(test())
