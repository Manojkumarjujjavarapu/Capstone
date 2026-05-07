import pandas as pd
import warnings
from statsmodels.tsa.statespace.sarimax import SARIMAX
import numpy as np

warnings.filterwarnings("ignore")

class SARIMAModel:
    """
    Seasonal ARIMA (SARIMAX) Forecasting Model.
    Supports weekly seasonality to capture weekend spikes in luxury retail.
    """
    def __init__(self):
        self.model = None

    def train(self, df: pd.DataFrame):
        """
        Train SARIMA(1,1,1)x(1,1,1,7) on quantity.
        """
        df = df.sort_values('timestamp')
        y = df['quantity'].values
        
        # Train SARIMA with weekly seasonality (7 days)
        sarima = SARIMAX(
            y, 
            order=(1, 1, 1), 
            seasonal_order=(1, 1, 1, 7),
            enforce_stationarity=False,
            enforce_invertibility=False
        )
        self.model = sarima.fit(disp=False)
        return self.model

    def predict(self, steps: int = 7) -> dict:
        """
        Predict future demand with confidence intervals.
        """
        if not self.model:
            raise ValueError("Model is not trained.")
            
        forecast_obj = self.model.get_forecast(steps=steps)
        pred_mean = forecast_obj.predicted_mean
        conf_int = forecast_obj.conf_int(alpha=0.05) # 95% confidence
        
        # Clamp negative values
        forecast = [max(0, int(val)) for val in pred_mean]
        lower = [max(0, int(val[0])) for val in conf_int]
        upper = [max(0, int(val[1])) for val in conf_int]
        
        return {
            "forecast": forecast,
            "confidence_lower": lower,
            "confidence_upper": upper,
            "model_type": "SARIMA"
        }
