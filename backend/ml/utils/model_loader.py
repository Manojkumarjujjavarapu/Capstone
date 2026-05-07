import logging
from ml.models.registry.model_registry import ModelRegistry

logger = logging.getLogger("shopnex.ml.loader")
registry = ModelRegistry()

# Global cache for singleton pattern
_MODELS = {
    "anomaly": None,
    "forecast": None
}

async def load_anomaly_model():
    """
    Returns the singleton anomaly model from the registry.
    """
    if _MODELS["anomaly"] is None:
        model = registry.load_active_anomaly_model()
        if not model:
            logger.warning("Anomaly model not found in registry. Training needed.")
            from ml.pipelines.retrain_pipeline import run_retraining
            await run_retraining()
            model = registry.load_active_anomaly_model()
        _MODELS["anomaly"] = model
    return _MODELS["anomaly"]

async def load_forecast_model():
    """
    Returns the singleton forecast model from the registry.
    """
    if _MODELS["forecast"] is None:
        model = registry.load_active_forecast_model()
        if not model:
            logger.warning("Forecast model not found in registry. Training needed.")
            from ml.pipelines.retrain_pipeline import run_retraining
            await run_retraining()
            model = registry.load_active_forecast_model()
        _MODELS["forecast"] = model
    return _MODELS["forecast"]

def are_models_loaded() -> bool:
    return registry.load_active_forecast_model() is not None and registry.load_active_anomaly_model() is not None

