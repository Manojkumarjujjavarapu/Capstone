import asyncio
import pandas as pd
from ml.pipelines.data_pipeline import get_historical_data
from ml.utils.model_loader import load_anomaly_model, load_forecast_model
from ml.models.anomaly_model import predict_anomaly
from ml.business_insights.insight_generator import generate_business_insights
from ml.monitoring.drift_detector import detect_drift
from ml.models.registry.model_registry import ModelRegistry

async def test_improvements():
    print("==================================================")
    print("🚀 TESTING ML IMPROVEMENTS & ADDED VALUE 🚀")
    print("==================================================\n")
    
    # 1. Load Data
    from database import get_database
    db = get_database()
    product = await db.products.find_one({})
    if not product:
        print("❌ No products found.")
        return
        
    product_id = str(product["_id"])
    df = await get_historical_data(product_id)
    
    if df.empty:
        print("❌ No data found for product.")
        return
        
    print(f"✅ Loaded {len(df)} historical records for analysis.")
    
    # 2. Load Models via Registry (Proves Model Management works)
    registry = ModelRegistry()
    status = registry.get_status()
    print("\n--- 🗄️ MODEL REGISTRY STATUS ---")
    print(f"Active Forecast Model : {status.get('active_model')} ({status.get('version')})")
    print(f"Baseline MAE          : {status.get('mae'):.2f}")
    
    anomaly_model = await load_anomaly_model()
    forecast_model = await load_forecast_model()
    
    # 3. Simulate an Inference Request (Proves Explainability & Confidence Intervals)
    # Let's pick the last row and artificially inject a massive spike to force an anomaly
    latest = df.iloc[-1].copy()
    normal_qty = float(latest['quantity'])
    normal_price = float(latest['price'])
    
    spike_qty = normal_qty * 5 # 5x volume spike
    drop_price = normal_price * 0.5 # 50% price drop
    
    print("\n--- 🚨 ANOMALY DETECTION & EXPLAINABILITY ---")
    print(f"Simulating a sudden event: Quantity spiked to {spike_qty}, Price dropped to {drop_price}.")
    anomaly_dict = predict_anomaly(anomaly_model, df, spike_qty, drop_price)
    
    print(f"Is Anomaly? : {anomaly_dict['is_anomaly']}")
    print(f"Anomaly Score: {anomaly_dict['score']:.4f}")
    print("Explanation Reasons:")
    for r in anomaly_dict['reasons']:
        print(f"  -> {r}")
        
    print("\n--- 📈 FORECASTING & CONFIDENCE INTERVALS ---")
    forecast_dict = forecast_model.predict(steps=7)
    forecasts = forecast_dict['forecast']
    lower = forecast_dict['confidence_lower']
    upper = forecast_dict['confidence_upper']
    
    print("Next 7 Days Forecast with 95% Confidence Bounds:")
    for i in range(7):
        print(f"  Day {i+1}: {forecasts[i]:.0f} units (Range: {lower[i]:.0f} to {upper[i]:.0f})")
        
    print("\n--- 💼 BUSINESS INTELLIGENCE LAYER ---")
    insights = generate_business_insights(forecast_dict, anomaly_dict)
    print("Actionable Insights Generated from ML Data:")
    for i in insights:
        print(f"  -> {i}")
        
    print("\n--- 📉 DRIFT DETECTION ---")
    drift_status = await detect_drift(product_id)
    print(f"Drift Status: {drift_status.get('status').upper()}")
    print(f"Recent MAE (last 14 days): {drift_status.get('recent_mae', 0):.2f}")
    print(f"Registered Baseline MAE  : {drift_status.get('baseline_mae', 0):.2f}")
    
    print("\n==================================================")
    print("✅ TEST COMPLETE")
    print("==================================================")

if __name__ == "__main__":
    from database import connect_to_mongo
    async def run():
        await connect_to_mongo()
        await test_improvements()
    asyncio.run(run())
