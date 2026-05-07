from statsmodels.tsa.statespace.sarimax import SARIMAX
import pandas as pd
import pickle
import os
import warnings

from ml.features.feature_engineering import engineer_features

warnings.filterwarnings("ignore")

EXOG_FEATURES = [
    "price",
    "discount",
    "is_weekend",
    "marketing_spend"
]


def train_forecast_model(
    df: pd.DataFrame,
    save_path="backend/ml/models/forecast.pkl"
):

    df = engineer_features(df)

    df = df.sort_values("timestamp")

    y = df["quantity"]

    exog = df[EXOG_FEATURES]

    model = SARIMAX(
        y,
        exog=exog,
        order=(2, 1, 2),
        seasonal_order=(1, 1, 1, 7),
        enforce_stationarity=False,
        enforce_invertibility=False
    )

    fitted_model = model.fit(disp=False)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    with open(save_path, "wb") as f:
        pickle.dump(fitted_model, f)

    print("Forecast model trained successfully")

    return fitted_model


def predict_forecast(
    model,
    future_df: pd.DataFrame,
    steps=7
):

    future_df = engineer_features(future_df)

    future_exog = future_df[EXOG_FEATURES]

    forecast = model.forecast(
        steps=steps,
        exog=future_exog
    )

    results = []

    for i, value in enumerate(forecast):

        results.append({
            "day": i + 1,
            "predicted_quantity": max(0, int(value)),
            "trend": (
                "upward"
                if value > forecast.mean()
                else "stable"
            )
        })

    return results
