import json
import os
import pickle
from datetime import datetime
from ml.ml_config import ml_settings
from ml.models.forecasting.forecast_factory import ForecastFactory

class ModelRegistry:
    """
    MLOps Registry for managing model versions, metadata, and active deployments.
    """
    def __init__(self):
        self.registry_dir = ml_settings.REGISTRY_DIR
        self.metadata_path = os.path.join(self.registry_dir, "metadata.json")
        os.makedirs(self.registry_dir, exist_ok=True)
        self._init_metadata()

    def _init_metadata(self):
        if not os.path.exists(self.metadata_path):
            with open(self.metadata_path, 'w') as f:
                json.dump({
                    "active_forecast": None,
                    "active_anomaly": None,
                    "models": []
                }, f, indent=4)

    def _read_metadata(self):
        with open(self.metadata_path, 'r') as f:
            return json.load(f)

    def _write_metadata(self, data):
        with open(self.metadata_path, 'w') as f:
            json.dump(data, f, indent=4)

    def save_model(self, model_obj, model_type: str, mae: float = None, rmse: float = None):
        """
        Saves a trained model as a timestamped version and registers it.
        """
        timestamp = int(datetime.utcnow().timestamp())
        filename = f"{model_type.lower()}_v{timestamp}.pkl"
        filepath = os.path.join(self.registry_dir, filename)

        # Handle factory models (ARIMA/SARIMA classes wrap statsmodels)
        save_obj = model_obj.model if hasattr(model_obj, "model") else model_obj

        with open(filepath, 'wb') as f:
            pickle.dump(save_obj, f)

        meta = self._read_metadata()
        model_entry = {
            "id": filename,
            "type": model_type.upper(),
            "created_at": datetime.utcnow().isoformat(),
            "mae": mae,
            "rmse": rmse
        }
        meta["models"].append(model_entry)
        
        # Auto-promote if it's the only one
        if model_type.upper() in ["ARIMA", "SARIMA"] and not meta.get("active_forecast"):
            meta["active_forecast"] = filename
            
        if "ANOMALY" in model_type.upper():
            meta["active_anomaly"] = filename
            
        self._write_metadata(meta)
        return filename

    def promote_model(self, model_id: str):
        meta = self._read_metadata()
        for m in meta["models"]:
            if m["id"] == model_id:
                if "FORECAST" in m["type"] or m["type"] in ["ARIMA", "SARIMA"]:
                    meta["active_forecast"] = model_id
                elif "ANOMALY" in m["type"]:
                    meta["active_anomaly"] = model_id
                self._write_metadata(meta)
                return True
        return False

    def load_active_forecast_model(self):
        meta = self._read_metadata()
        active_id = meta.get("active_forecast")
        if not active_id:
            return None
            
        filepath = os.path.join(self.registry_dir, active_id)
        if not os.path.exists(filepath):
            return None
            
        with open(filepath, 'rb') as f:
            stats_model = pickle.load(f)
            
        # Wrap it in the factory class
        model_type = "SARIMA" if "sarima" in active_id.lower() else "ARIMA"
        factory_model = ForecastFactory.get_model(model_type)
        factory_model.model = stats_model
        return factory_model

    def load_active_anomaly_model(self):
        meta = self._read_metadata()
        active_id = meta.get("active_anomaly")
        if not active_id:
            return None
            
        filepath = os.path.join(self.registry_dir, active_id)
        if not os.path.exists(filepath):
            return None
            
        with open(filepath, 'rb') as f:
            return pickle.load(f)
            
    def get_status(self):
        meta = self._read_metadata()
        active_forecast = None
        for m in meta["models"]:
            if m["id"] == meta.get("active_forecast"):
                active_forecast = m
                break
                
        if not active_forecast:
            return {"status": "No active models"}
            
        return {
            "active_model": active_forecast.get("type"),
            "version": active_forecast.get("id"),
            "mae": active_forecast.get("mae"),
            "rmse": active_forecast.get("rmse"),
            "last_trained": active_forecast.get("created_at")
        }
