import pandas as pd
import numpy as np


def engineer_features(df: pd.DataFrame):

    df = df.copy()

    # Initialize expected columns if missing
    expected_cols = ["quantity", "price", "stock", "rating", "review_count", 
                     "shipping_cost", "profit_margin", "discount", "marketing_spend"]
    for col in expected_cols:
        if col not in df.columns:
            df[col] = 0.0

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # Time Features
    df["hour"] = df["timestamp"].dt.hour
    df["day_of_week"] = df["timestamp"].dt.dayofweek
    df["month"] = df["timestamp"].dt.month
    df["quarter"] = df["timestamp"].dt.quarter
    df["week_of_year"] = df["timestamp"].dt.isocalendar().week.astype(int)

    df["is_weekend"] = (
        df["day_of_week"] >= 5
    ).astype(int)

    # Rolling Features
    df = df.sort_values("timestamp")

    df["rolling_7d_avg"] = (
        df["quantity"]
        .rolling(window=7, min_periods=1)
        .mean()
    )

    df["rolling_30d_avg"] = (
        df["quantity"]
        .rolling(window=30, min_periods=1)
        .mean()
    )

    # Growth
    df["sales_growth_rate"] = (
        df["quantity"]
        .pct_change()
        .replace([np.inf, -np.inf], 0)
        .fillna(0)
    )

    # Price Change %
    df["price_change_pct"] = (
        df["price"]
        .pct_change()
        .replace([np.inf, -np.inf], 0)
        .fillna(0)
    )

    # Encode categorical features
    categorical_cols = [
        "category",
        "brand",
        "payment_method",
        "region"
    ]

    for col in categorical_cols:
        if col in df.columns:
            df[col] = df[col].astype("category").cat.codes
        else:
            df[col] = 0

    df.fillna(0, inplace=True)

    return df
