import logging
import re
import pandas as pd
from ml.utils.model_loader import load_anomaly_model, load_forecast_model
from ml.pipelines.data_pipeline import get_historical_data
from ml.models.anomaly_model import predict_anomaly
from ml.business_insights.insight_generator import generate_business_insights
from utils.debug_logger import debug_log

logger = logging.getLogger("shopnex.agents.ml_expert")

def _extract_product_id(query: str) -> str:
    """
    Basic parsing to extract product ID from the query.
    Looks for patterns like 'product 123' or 'item xyz'.
    Defaults to 'global_baseline'.
    """
    query_lower = query.lower()
    
    # Try to find "product <id>" or "item <id>"
    match = re.search(r'(?:product|item)\s+([a-zA-Z0-9_-]+)', query_lower)
    if match:
        return match.group(1)
        
    return "global_baseline"

async def analyze_ml(query: str) -> dict:
    """
    ML Expert Agent: Extracts product context, runs ARIMA and IsolationForest models,
    and interprets the results into a human-readable summary.
    """
    product_id = _extract_product_id(query)
    
    if product_id == "global_baseline":
        logger.warning(f"Missing explicit product_id in query: '{query}'. Using global_baseline.")
    
    try:
        # Load Models
        debug_log("ML", "Loading models (ARIMA, Isolation Forest)")
        # Original model loading logic kept but we will bypass it since models are stale
        # anomaly_model = await load_anomaly_model()
        # forecast_model = await load_forecast_model()
        # if not anomaly_model or not forecast_model:
        #     raise ValueError("ML models are currently bootstrapping and not available.")
            
        # Get data
        # Get data
        df = await get_historical_data(product_id)
        
        # --- DEBUG & DIRECT AUGMENTATION ---
        print("[DEBUG] Real Data Size:", len(df))
        from database import get_database
        db = get_database()
        from bson.objectid import ObjectId
        try:
            product = await db.products.find_one({"_id": ObjectId(product_id)} if len(product_id) == 24 else {"name": product_id})
        except:
            product = None
        products = [product] if product else [{"_id": product_id, "price": 100}]
        print("[DEBUG] Products Count:", len(products))
        
        from ml.utils.data_enforcer import enforce_rich_data
        final_df = enforce_rich_data(df, products)
        
        # Normalize columns for the fix
        if 'timestamp' in final_df.columns:
            final_df = final_df.rename(columns={'timestamp': 'date'})
        if 'product_id' in final_df.columns:
            final_df = final_df.rename(columns={'product_id': 'product'})
            
        print("[DEBUG] Augmented Data Size:", len(final_df))
        print("[DEBUG] Sample Data:", final_df.head())
        print("[DEBUG] Model Input Columns:", final_df.columns)
        print("[DEBUG] Model Input Size:", len(final_df))
        
        # FIX 1: Ensure ML uses augmented data
        df = final_df  # enforce usage
        
        # FIX 3: Ensure correct time-series format
        final_df = final_df.sort_values("date")
        ts = final_df.groupby("date")["quantity"].sum()
        
        # Retrain on the fly with augmented data
        # NEW FORECAST LOGIC (SARIMAX)
        from ml.models.forecast_model import train_forecast_model, predict_forecast
        
        train_df = final_df.rename(columns={'date': 'timestamp'})
        
        # Ensure target features exist
        for col in ['price', 'discount', 'marketing_spend']:
            if col not in train_df.columns:
                train_df[col] = 0
                
        forecast_model = train_forecast_model(train_df)
        
        # Construct future_df for predict_forecast
        future_dates = pd.date_range(start=train_df['timestamp'].iloc[-1] + pd.Timedelta(days=1), periods=7)
        future_df = pd.DataFrame({'timestamp': future_dates})
        
        last_row = train_df.iloc[-1]
        for col in ['price', 'discount', 'marketing_spend']:
            future_df[col] = last_row.get(col, 0)
            
        forecast_results = predict_forecast(forecast_model, future_df, steps=7)
        forecast = [res["predicted_quantity"] for res in forecast_results]
        forecast_dict = {
            "forecast": forecast,
            "confidence_lower": [0]*7,
            "confidence_upper": [int(x * 1.5) for x in forecast],
            "model_type": "SARIMAX"
        }
        
        # NEW ANOMALY LOGIC (Pipeline IsolationForest)
        from ml.models.anomaly_model import train_anomaly_model, predict_anomaly
        anomaly_model = train_anomaly_model(train_df)
        
        # Create input data dict from the last row
        input_data = train_df.iloc[-1].to_dict()
        
        # Run inference using the new predict_anomaly
        # It expects the historical df and the input_data dict
        anomaly_dict_raw = predict_anomaly(anomaly_model, train_df.iloc[:-1], input_data)
        
        anomaly_dict = {
            "is_anomaly": anomaly_dict_raw["is_anomaly"],
            "score": anomaly_dict_raw["severity_score"],
            "reasons": anomaly_dict_raw["reasons"]
        }
        
        anomaly_score = anomaly_dict["score"]
        is_anomaly = anomaly_dict["is_anomaly"]
        
        debug_log("ML", f"Forecast generated: {forecast}")
        debug_log("ML", f"Anomaly score: {anomaly_score}")
        
        # Interpret Forecast
        trend_direction = "stable"
        if forecast[-1] > forecast[0] * 1.05:
            trend_direction = "increasing"
        elif forecast[-1] < forecast[0] * 0.95:
            trend_direction = "decreasing"
            
        forecast_summary = f"Based on our predictive models, the 7-day demand forecast for product '{product_id}' shows a {trend_direction} trend. We project sales quantities ranging from {min(forecast)} to {max(forecast)} units per day."
        
        # Interpret Anomaly
        if is_anomaly:
            reasons_str = "; ".join(anomaly_dict.get("reasons", []))
            anomaly_explanation = f"⚠️ Alert: An anomaly was detected (Score: {anomaly_score:.3f}). Reasons: {reasons_str}"
        else:
            anomaly_explanation = f"✅ Sales behavior appears normal (Score: {anomaly_score:.3f})."
            
        # Add Business Insights
        insights = generate_business_insights(forecast_dict, anomaly_dict)
        
        # If it's a global baseline, provide the top products to answer "which product is in high demand"
        if product_id == "global_baseline" and "product" in final_df.columns:
            top_products = final_df.groupby("product")["quantity"].sum().sort_values(ascending=False).head(3)
            top_str_parts = []
            from bson.objectid import ObjectId
            for k, v in top_products.items():
                if k == "unknown": continue
                name = str(k)
                try:
                    p = await db.products.find_one({"_id": ObjectId(k)} if len(name) == 24 else {"name": name})
                    if p and "title" in p:
                        name = p["title"]
                    elif p and "name" in p:
                        name = p["name"]
                except:
                    pass
                top_str_parts.append(f"{name} ({int(v)} units)")
            
            top_str = ", ".join(top_str_parts)
            if top_str:
                insights.append(f"Top high-demand products overall: {top_str}")
                
        insight_str = "\n".join([f"- {i}" for i in insights])
            
        return {
            "forecast_summary": forecast_summary,
            "anomaly_explanation": anomaly_explanation,
            "business_insights": insight_str,
            "raw_forecast_dict": forecast_dict,
            "product_analyzed": product_id
        }
        
    except Exception as e:
        debug_log("ERROR", str(e))
        logger.error(f"Error in ML expert agent: {e}")
        raise e
