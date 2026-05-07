import asyncio
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error
from ml.models.registry.model_registry import ModelRegistry
from ml.models.forecasting.arima_model import ARIMAModel
from ml.models.forecasting.sarima_model import SARIMAModel
from ml.models.anomaly_model import train_anomaly_model
from ml.pipelines.data_pipeline import get_historical_data
from database import get_database, connect_to_mongo
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("shopnex.ml.retrain")

async def run_retraining():
    """
    Automated Retraining Pipeline.
    1. Fetches latest data.
    2. Trains ARIMA and SARIMA.
    3. Evaluates MAE/RMSE.
    4. Registers the best model as active.
    5. Retrains Anomaly Detection.
    """
    logger.info("Starting MLOps Auto-Retraining Pipeline...")
    registry = ModelRegistry()
    db = get_database()
    
    # We train a global model on a primary flagship product for simplicity in this demo,
    # or aggregate data. In production, we'd train a model per product or a global generalized model.
    # We will use P101 (or first available) as the primary training baseline for the single model architecture.
    product = await db.products.find_one({})
    if not product:
        logger.error("No products found for training.")
        return
        
    prod_id = str(product["_id"])
    df = await get_historical_data(prod_id)
    
    if len(df) < 50:
        logger.warning("Insufficient data for training. Need at least 50 records.")
        return
        
    # --- 1. Train & Evaluate Forecasting Models ---
    series = df['quantity'].values
    split_idx = int(len(series) * 0.8)
    train, test = series[:split_idx], series[split_idx:]
    
    # ARIMA
    arima = ARIMAModel()
    try:
        arima.model = arima.train(df.iloc[:split_idx])
        arima_pred = arima.predict(steps=len(test))["forecast"]
        arima_mae = mean_absolute_error(test, arima_pred)
        arima_rmse = np.sqrt(mean_squared_error(test, arima_pred))
    except Exception as e:
        logger.error(f"ARIMA training failed: {e}")
        arima_mae = float('inf')
        
    # SARIMA
    sarima = SARIMAModel()
    try:
        sarima.model = sarima.train(df.iloc[:split_idx])
        sarima_pred = sarima.predict(steps=len(test))["forecast"]
        sarima_mae = mean_absolute_error(test, sarima_pred)
        sarima_rmse = np.sqrt(mean_squared_error(test, sarima_pred))
    except Exception as e:
        logger.error(f"SARIMA training failed: {e}")
        sarima_mae = float('inf')
        
    # Determine Winner
    if arima_mae < sarima_mae:
        winner = arima
        w_type = "ARIMA"
        w_mae = arima_mae
        w_rmse = arima_rmse
    else:
        winner = sarima
        w_type = "SARIMA"
        w_mae = sarima_mae
        w_rmse = sarima_rmse
        
    # Train final winner on FULL dataset
    winner.model = winner.train(df)
    
    # Save to registry
    registry.save_model(winner, model_type=w_type, mae=float(w_mae), rmse=float(w_rmse))
    logger.info(f"Registered new {w_type} forecast model. MAE: {w_mae:.2f}")

    # --- 2. Train Anomaly Detection ---
    anomaly_model = train_anomaly_model(df, save_path="/dev/null") # We won't save via pickle directly
    registry.save_model(anomaly_model, model_type="ANOMALY", mae=None, rmse=None)
    logger.info("Registered new Isolation Forest anomaly model.")

    logger.info("MLOps Auto-Retraining Pipeline Complete.")

async def main():
    await connect_to_mongo()
    await run_retraining()

if __name__ == "__main__":
    asyncio.run(main())
