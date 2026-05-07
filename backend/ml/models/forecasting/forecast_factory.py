from typing import Union
from ml.models.forecasting.arima_model import ARIMAModel
from ml.models.forecasting.sarima_model import SARIMAModel
from ml.ml_config import ml_settings

class ForecastFactory:
    """
    Factory to instantiate the active forecasting model.
    """
    @staticmethod
    def get_model(model_type: str = None) -> Union[ARIMAModel, SARIMAModel]:
        """
        Returns the instantiated model class based on config or explicit request.
        """
        if not model_type:
            model_type = ml_settings.ACTIVE_FORECAST_MODEL
            
        model_type = model_type.upper()
        
        if model_type == "SARIMA":
            return SARIMAModel()
        elif model_type == "ARIMA":
            return ARIMAModel()
        else:
            raise ValueError(f"Unsupported forecast model type: {model_type}")
