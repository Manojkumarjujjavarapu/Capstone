from fastapi import APIRouter
from agents.ml_expert_agent import analyze_ml as ml_run
from agents.data_analyst_agent import analyze_data
from datetime import datetime, timedelta
import pandas as pd

router = APIRouter()

@router.get("/forecast")
async def get_forecast():
    # Use existing ML pipeline to get raw forecast
    result = await ml_run("predict demand for global_baseline")
    forecast_list = result["raw_forecast_dict"]["forecast"]
    
    # Format for frontend
    data = []
    base_date = datetime.utcnow()
    for i, val in enumerate(forecast_list):
        date_str = (base_date + timedelta(days=i+1)).strftime("%Y-%m-%d")
        data.append({"date": date_str, "value": val})
        
    return {"data": data}

@router.get("/anomalies")
async def get_anomalies():
    # Fetch historical data using existing pipeline components
    from ml.pipelines.data_pipeline import get_historical_data
    from ml.utils.data_enforcer import enforce_rich_data
    from database import get_database
    
    db = get_database()
    try:
        products = await db.products.find({}).to_list(length=1)
    except:
        products = []
    if not products:
        products = [{"_id": "global_baseline", "price": 100}]
        
    df = await get_historical_data("global_baseline")
    final_df = enforce_rich_data(df, products)
    
    # Get recent 30 days for display
    recent_df = final_df.tail(30).copy()
    
    # Compute anomalies dynamically using existing ML logic
    from sklearn.ensemble import IsolationForest
    from ml.ml_config import ml_settings
    model = IsolationForest(contamination=ml_settings.ANOMALY_CONTAMINATION, random_state=42)
    X = recent_df[['quantity', 'price']].fillna(0)
    model.fit(X)
    preds = model.predict(X)
    
    data = []
    for idx, row in recent_df.iterrows():
        # Ensure correct date parsing depending on the synthetic engine output
        date_val = row.get('date', row.get('timestamp'))
        if isinstance(date_val, str):
            date_str = date_val[:10]
        else:
            date_str = date_val.strftime("%Y-%m-%d")
            
        data.append({
            "date": date_str,
            "value": int(row['quantity']),
            "anomaly": bool(preds[X.index.get_loc(idx)] == -1)
        })
        
    return {"data": data}

@router.get("/top-products")
async def get_top_products():
    # Use existing ML pipeline
    result = await analyze_data("top selling products")
    top_5 = result["data_summary"]["top_5_products"]
    
    data = []
    for item in top_5:
        # Convert _id object to string cleanly if necessary
        product_name = str(item.get("product_id", "Unknown"))
        if len(product_name) == 24:
            product_name = f"Product {product_name[:4]}" # Shorten MongoDB ID for graph display
            
        data.append({
            "product": product_name,
            "quantity": int(item["quantity_sold"])
        })
        
    return {"data": data}
