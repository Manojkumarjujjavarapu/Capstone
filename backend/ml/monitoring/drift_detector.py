import asyncio
import pandas as pd
from ml.pipelines.data_pipeline import get_historical_data
from ml.models.registry.model_registry import ModelRegistry
import logging

logger = logging.getLogger("shopnex.ml.drift")

async def detect_drift(product_id: str) -> dict:
    """
    Lightweight drift detection system.
    Evaluates the historical accuracy of the active model over the last 14 days
    to determine if it has degraded beyond acceptable thresholds.
    """
    registry = ModelRegistry()
    model = registry.load_active_forecast_model()
    
    if not model:
        return {"status": "no_active_model"}
        
    df = await get_historical_data(product_id)
    if len(df) < 30:
        return {"status": "insufficient_data"}
        
    # Test on last 14 days
    recent_actuals = df.tail(14)
    past_df = df.iloc[:-14]
    
    try:
        # Re-train temporarily on past to predict recent
        model.train(past_df)
        predictions = model.predict(steps=14)["forecast"]
        
        actuals = recent_actuals['quantity'].values
        
        errors = [abs(a - p) for a, p in zip(actuals, predictions)]
        avg_error = sum(errors) / 14.0
        
        # Check against registered MAE baseline
        status = registry.get_status()
        baseline_mae = status.get("mae", float('inf'))
        
        is_drifting = False
        if baseline_mae != float('inf') and avg_error > (baseline_mae * 1.5):
            is_drifting = True
            logger.warning(f"Drift Detected! Recent Error: {avg_error:.2f} > Baseline MAE: {baseline_mae:.2f}")
            
        return {
            "status": "drift_detected" if is_drifting else "stable",
            "recent_mae": avg_error,
            "baseline_mae": baseline_mae,
            "drift_ratio": avg_error / baseline_mae if baseline_mae > 0 else 0
        }
        
    except Exception as e:
        logger.error(f"Drift detection failed: {e}")
        return {"status": "error", "message": str(e)}
