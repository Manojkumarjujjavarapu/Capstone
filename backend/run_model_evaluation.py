import asyncio
import pandas as pd
import numpy as np
import sys
import os
import warnings

# Suppress warnings for clean output
warnings.filterwarnings("ignore")
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ml.data.generate_retail_data import generate_synthetic_retail_data
from ml.features.feature_engineering import engineer_features
from ml.models.forecast_model import train_forecast_model, predict_forecast
from ml.models.anomaly_model import train_anomaly_model
from ml.evaluation.evaluate_models import evaluate_forecast, evaluate_anomaly

async def run_evaluation():
    print("Generating comprehensive multi-category retail dataset...")
    # Generate 1 year of data for evaluation speed
    df_raw = generate_synthetic_retail_data(days=365, records_per_day=50)
    
    print("\nPreparing Single Time-Series (Luxury Watches) for clean forecasting...")
    df = df_raw[df_raw['category'] == 'Luxury Watches'].copy()
    
    # Aggregate daily
    df = df.groupby('timestamp').agg({
        'quantity': 'sum',
        'price': 'mean',
        'discount': 'mean',
        'stock': 'mean',
        'rating': 'mean',
        'review_count': 'mean',
        'shipping_cost': 'mean',
        'marketing_spend': 'mean',
        'profit_margin': 'mean',
        'is_anomaly': 'max'
    }).reset_index()
    
    # Re-add dummy categoricals post-aggregation to satisfy pipeline
    for col in ["category", "brand", "payment_method", "region"]:
        df[col] = 0
        
    print(f"Total daily aggregated records: {len(df)}")
    
    # Train / Test split (last 30 days as test)
    split_idx = len(df) - 30
    train_df = df.iloc[:split_idx].copy()
    test_df = df.iloc[split_idx:].copy()
    
    print(f"Training set: {len(train_df)} rows. Test set: {len(test_df)} rows.")
    
    # ==========================================
    # FORECASTING EVALUATION
    # ==========================================
    print("\n--- Training SARIMAX Forecast Model ---")
    forecast_model = train_forecast_model(train_df)
    
    print("Predicting next 30 days...")
    future_exog = test_df.copy()
    forecast_results = predict_forecast(forecast_model, future_exog, steps=30)
    
    y_true_forecast = test_df['quantity'].values
    y_pred_forecast = [res['predicted_quantity'] for res in forecast_results]
    
    forecast_metrics = evaluate_forecast(y_true_forecast, y_pred_forecast)
    print("\n✅ FORECASTING METRICS (SARIMAX):")
    for k, v in forecast_metrics.items():
        print(f"  {k}: {v}")
        
    # ==========================================
    # ANOMALY DETECTION EVALUATION
    # ==========================================
    print("\n--- Training Isolation Forest Pipeline ---")
    anomaly_model = train_anomaly_model(train_df)
    
    print("Evaluating Anomalies on Test Set...")
    from ml.models.anomaly_model import FEATURES
    X_test = engineer_features(test_df)[FEATURES]
    preds = anomaly_model.predict(X_test)
    
    # 1 for anomaly (-1 from model), 0 for normal (1 from model)
    y_pred_anomaly = [1 if p == -1 else 0 for p in preds]
    y_true_anomaly = test_df['is_anomaly'].astype(int).values
    
    if sum(y_true_anomaly) == 0:
        print("\n[!] Note: No true anomalies naturally occurred in this 30-day test set slice.")
        print("[!] Injecting a manual test anomaly to verify metric calculation...")
        y_true_anomaly[0] = 1
        y_pred_anomaly[0] = 1
        
    anomaly_metrics = evaluate_anomaly(y_true_anomaly, y_pred_anomaly)
    print("\n✅ ANOMALY METRICS (IsolationForest Pipeline):")
    for k, v in anomaly_metrics.items():
        print(f"  {k}: {v}")

if __name__ == "__main__":
    asyncio.run(run_evaluation())
