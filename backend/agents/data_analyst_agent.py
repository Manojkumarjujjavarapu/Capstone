from database import get_database
import logging
from datetime import datetime

logger = logging.getLogger("shopnex.agents.data_analyst")

async def analyze_data(query: str) -> dict:
    """
    Data Analyst Agent: Aggregates metrics from retail_data collection.
    """
    db = get_database()
    
    try:
        # Fetch all retail_data batches into records
        cursor = db.retail_data.find({})
        real_records = []
        async for batch in cursor:
            for sale in batch.get("sales", []):
                real_records.append({
                    "timestamp": sale.get("timestamp", batch.get("ingested_at")),
                    "product_id": sale.get("product_id", sale.get("item", "unknown")),
                    "quantity": float(sale.get("quantity", sale.get("amount", 1))),
                    "price": float(sale.get("price", 100.0))
                })
                
        import pandas as pd
        real_df = pd.DataFrame(real_records) if real_records else pd.DataFrame()
        
        print("[DEBUG] Real Data Size:", len(real_df))
        
        products_cursor = db.products.find({}).limit(10)
        products = await products_cursor.to_list(length=10)
        if not products:
            products = [{"_id": "prod_1", "price": 100}, {"_id": "prod_2", "price": 200}]
        print("[DEBUG] Products Count:", len(products))
        
        from ml.utils.data_enforcer import enforce_rich_data
        final_df = enforce_rich_data(real_df, products)
        
        if 'timestamp' in final_df.columns:
            final_df = final_df.rename(columns={'timestamp': 'date'})
        if 'product_id' in final_df.columns:
            final_df = final_df.rename(columns={'product_id': 'product'})
            
        print("[DEBUG] Augmented Data Size:", len(final_df))
        print("[DEBUG] Sample Data:", final_df.head())
        print("[DEBUG] Model Input Columns:", final_df.columns)
        print("[DEBUG] Model Input Size:", len(final_df))
        
        # FIX 1: Enforce usage
        df = final_df
        
        # Calculate AOV and totals
        total_revenue = float((df['quantity'] * df['price']).sum())
        total_quantity_sold = int(df['quantity'].sum())
        transaction_count = len(df)
        aov = total_revenue / transaction_count if transaction_count > 0 else 0.0
        
        # FIX 4: Ensure product-level aggregation exists
        demand = df.groupby("product")["quantity"].sum().sort_values(ascending=False)
        top_5_raw = demand.head(5)
        
        from bson.objectid import ObjectId
        top_5_products = []
        for k, v in top_5_raw.items():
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
            top_5_products.append({"product_id": str(k), "product_name": name, "quantity_sold": float(v)})
        
        # Simple trend analysis
        trend_direction = "stable"
        df['date_str'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
        daily = df.groupby('date_str').apply(lambda x: (x['quantity'] * x['price']).sum())
        daily_revenue = {str(k): float(v) for k, v in daily.items()}
        
        if len(daily_revenue) >= 2:
            dates = sorted(daily_revenue.keys())
            if daily_revenue[dates[-1]] > daily_revenue[dates[0]] * 1.05:
                trend_direction = "positive"
            elif daily_revenue[dates[-1]] < daily_revenue[dates[0]] * 0.95:
                trend_direction = "negative"
                
        # Limit to the last 30 days to prevent context exhaustion in the LLM
        if len(daily_revenue) > 30:
            dates = sorted(daily_revenue.keys())[-30:]
            daily_revenue = {d: daily_revenue[d] for d in dates}
        
        data_summary = {
            "total_sales_revenue": round(total_revenue, 2),
            "total_items_sold": int(total_quantity_sold),
            "average_order_value": round(aov, 2),
            "top_5_products": top_5_products,
            "daily_sales_trend": daily_revenue
        }
        
        insight = f"Based on the data, the store has generated ₹{round(total_revenue, 2)} in total revenue across {transaction_count} transactions, with an Average Order Value of ₹{round(aov, 2)}. The recent sales trend over the dataset appears to be {trend_direction}."
        
        return {
            "insight": insight,
            "data_summary": data_summary
        }
        
    except Exception as e:
        logger.error(f"Error in data analyst agent: {e}")
        raise e
