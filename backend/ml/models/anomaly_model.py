from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
import pandas as pd
import pickle
import os

from ml.features.feature_engineering import engineer_features

FEATURES = [
    "quantity",
    "price",
    "discount",
    "stock",
    "rating",
    "review_count",
    "shipping_cost",
    "marketing_spend",
    "profit_margin",
    "rolling_7d_avg",
    "rolling_30d_avg",
    "sales_growth_rate",
    "price_change_pct",
    "is_weekend",
    "category",
    "brand"
]


def train_anomaly_model(
    df: pd.DataFrame,
    save_path="backend/ml/models/anomaly.pkl"
):

    df = engineer_features(df)

    X = df[FEATURES]

    pipeline = Pipeline([
        (
            "scaler",
            StandardScaler()
        ),
        (
            "model",
            IsolationForest(
                n_estimators=300,
                contamination=0.02,
                random_state=42,
                n_jobs=-1
            )
        )
    ])

    pipeline.fit(X)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    with open(save_path, "wb") as f:
        pickle.dump(pipeline, f)

    print("Anomaly model trained successfully")

    return pipeline


def explain_anomaly(row):

    reasons = []

    if row["quantity"] > row["rolling_30d_avg"] * 3:
        reasons.append(
            "Quantity spike detected compared to rolling average"
        )

    if row["price_change_pct"] < -0.4:
        reasons.append(
            "Extreme price drop detected"
        )

    if row["sales_growth_rate"] > 2:
        reasons.append(
            "Unusual sales growth rate"
        )

    if row["stock"] == 0:
        reasons.append(
            "Stock depletion anomaly"
        )

    if not reasons:
        reasons.append(
            "Behavior deviates from learned retail patterns"
        )

    return reasons


def predict_anomaly(
    model,
    df: pd.DataFrame,
    input_data: dict
):

    df = engineer_features(df)

    input_df = pd.DataFrame([input_data])

    combined_df = pd.concat([df.tail(30), input_df])

    combined_df = engineer_features(combined_df)

    input_processed = combined_df.tail(1)

    X_new = input_processed[FEATURES]

    score = float(
        model.decision_function(X_new)[0]
    )

    prediction = model.predict(X_new)[0]

    is_anomaly = bool(prediction == -1)

    reasons = []

    if is_anomaly:
        reasons = explain_anomaly(
            input_processed.iloc[0]
        )

    return {
        "is_anomaly": is_anomaly,
        "severity_score": round(abs(score), 4),
        "reasons": reasons
    }
