import asyncio
from ml.pipelines.data_pipeline import get_historical_data
from ml.models.anomaly_model import predict_anomaly
from ml.models.forecast_model import predict_forecast
from ml.utils.model_loader import load_anomaly_model, load_forecast_model
from database import connect_to_mongo, get_database

async def evaluate():
    await connect_to_mongo()
    db = get_database()
    
    # Check dataset size
    count = await db.retail_data.count_documents({})
    print(f"Total batches in retail_data: {count}")
    
    # Get historical data for P101
    df = await get_historical_data("P101")
    print(f"Data points for P101: {len(df)}")
    if len(df) > 0:
        print(f"Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        
evaluate_task = evaluate()
asyncio.run(evaluate_task)
