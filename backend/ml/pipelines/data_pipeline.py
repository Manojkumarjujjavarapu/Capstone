import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

async def get_historical_data(product_id: str) -> pd.DataFrame:
    """
    Load historical sales data from MongoDB for a specific product.
    Returns aggregated daily data.
    """
    from database import get_database
    db = get_database()
    
    # In a real scenario, we would filter by product_id inside the nested arrays
    # For this implementation, we will fetch all ingested batches and extract records.
    cursor = db.retail_data.find({})
    records = []
    
    async for batch in cursor:
        # Assuming batch has a "sales" array
        sales = batch.get("sales", [])
        for sale in sales:
            if sale.get("product_id") == product_id or sale.get("item") == product_id:
                records.append({
                    "product_id": product_id,
                    "timestamp": sale.get("timestamp", batch.get("ingested_at")),
                    "quantity": float(sale.get("quantity", sale.get("amount", 1))),
                    "price": float(sale.get("price", 100.0))
                })
                
    if not records:
        return pd.DataFrame()
        
    df = pd.DataFrame(records)
    
    # Convert timestamp and handle missing values
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df.fillna({'quantity': 0, 'price': df['price'].median() if not df.empty else 0}, inplace=True)
    
    # Aggregate to daily sales
    df.set_index('timestamp', inplace=True)
    daily_df = df.resample('D').agg({
        'quantity': 'sum',
        'price': 'mean'
    }).fillna({'quantity': 0}).reset_index()
    
    return daily_df

def generate_synthetic_data(product_id: str, days: int = 90) -> pd.DataFrame:
    """
    Generate a realistic synthetic daily dataset for training fallback.
    Includes some seasonality and random noise.
    """
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Base baseline
    base_quantity = random.randint(10, 50)
    base_price = random.uniform(100.0, 5000.0)
    
    quantities = []
    prices = []
    
    for d in dates:
        # Weekend bump
        weekend_multiplier = 1.5 if d.weekday() >= 5 else 1.0
        
        # Noise
        noise = random.uniform(0.8, 1.2)
        
        # Calculate quantity
        qty = int(base_quantity * weekend_multiplier * noise)
        
        # Introduce occasional anomaly
        if random.random() < 0.05:  # 5% chance of anomaly spike
            qty = qty * random.uniform(3.0, 5.0)
            
        quantities.append(qty)
        prices.append(round(base_price * random.uniform(0.95, 1.05), 2))
        
    df = pd.DataFrame({
        'timestamp': dates,
        'quantity': quantities,
        'price': prices
    })
    
    return df
