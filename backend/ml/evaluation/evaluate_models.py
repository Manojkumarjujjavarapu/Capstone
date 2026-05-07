from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    precision_score,
    recall_score,
    f1_score
)

import numpy as np


def evaluate_forecast(y_true, y_pred):

    mae = mean_absolute_error(y_true, y_pred)

    rmse = np.sqrt(
        mean_squared_error(y_true, y_pred)
    )

    r2 = r2_score(y_true, y_pred)

    mape = np.mean(
        np.abs((y_true - y_pred) / y_true)
    ) * 100

    return {
        "MAE": round(mae, 2),
        "RMSE": round(rmse, 2),
        "R2": round(r2, 4),
        "MAPE": round(mape, 2)
    }


def evaluate_anomaly(y_true, y_pred):

    return {
        "precision": round(
            precision_score(y_true, y_pred),
            4
        ),
        "recall": round(
            recall_score(y_true, y_pred),
            4
        ),
        "f1_score": round(
            f1_score(y_true, y_pred),
            4
        )
    }
