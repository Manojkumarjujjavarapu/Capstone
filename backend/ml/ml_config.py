import os
from pydantic_settings import BaseSettings

class MLConfig(BaseSettings):
    """
    MLOps Configuration Settings.
    Supports runtime adjustment via environment variables.
    """
    # Anomaly Detection
    ANOMALY_CONTAMINATION: float = float(os.getenv("ML_ANOMALY_CONTAMINATION", "0.05"))
    
    # Forecasting
    ACTIVE_FORECAST_MODEL: str = os.getenv("ML_ACTIVE_FORECAST_MODEL", "SARIMA")
    FORECAST_STEPS: int = int(os.getenv("ML_FORECAST_STEPS", "7"))
    
    # Model Registry
    REGISTRY_DIR: str = os.getenv("ML_REGISTRY_DIR", "backend/ml/models/registry")
    
    # Auto-Retraining
    ENABLE_AUTO_RETRAIN: bool = os.getenv("ML_ENABLE_AUTO_RETRAIN", "true").lower() == "true"
    
    class Config:
        env_file = ".env"
        extra = "ignore"

ml_settings = MLConfig()
