import asyncio
from database import connect_to_mongo
from routes.ml_routes import get_forecast, get_anomalies

async def run():
    await connect_to_mongo()
    print("Testing Forecast Endpoint...")
    res1 = await get_forecast()
    print("Forecast:", res1)
    
    print("\nTesting Anomalies Endpoint...")
    res2 = await get_anomalies()
    print("Anomalies generated successfully. Total:", len(res2.get('data', [])))

asyncio.run(run())
