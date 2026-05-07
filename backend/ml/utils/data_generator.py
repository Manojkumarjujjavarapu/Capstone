import asyncio
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from database import get_database, connect_to_mongo, close_mongo_connection

async def generate_synthetic_luxury_data(days: int = 730):
    """
    Generates 2 years of highly realistic synthetic daily sales data for luxury products
    and inserts it directly into the retail_data MongoDB collection.
    """
    print("🚀 Connecting to MongoDB...")
    await connect_to_mongo()
    db = get_database()
    
    print("🧹 Wiping old test data from retail_data...")
    await db.retail_data.delete_many({})
    
    print("🛍️ Fetching real products from database...")
    products = await db.products.find({}).limit(10).to_list(length=10)
    
    if not products:
        print("❌ No products found in DB! Seed the DB first.")
        await close_mongo_connection()
        return

    end_date = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    start_date = end_date - timedelta(days=days)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    total_records = 0
    anomalies_injected = []
    
    print(f"🧬 Generating {days} days of data for {len(products)} products...")
    
    batches = []
    
    for product in products:
        prod_id = str(product["_id"])
        base_price = float(product.get("price", 1000.0))
        base_quantity = random.randint(2, 15)  # Luxury items sell in smaller volumes
        
        # Monthly seasonality multipliers (Luxury sees spikes in Nov/Dec, dip in summer)
        seasonality = {
            1: 0.9, 2: 1.0, 3: 1.0, 4: 1.1, 5: 0.9, 6: 0.8,
            7: 0.8, 8: 0.9, 9: 1.1, 10: 1.2, 11: 2.0, 12: 2.5
        }
        
        # Pick 5 random days to be anomalies (e.g., flash sales, pricing errors)
        anomaly_indices = random.sample(range(len(dates)), 5)
        
        for i, d in enumerate(dates):
            month = d.month
            is_weekend = d.weekday() >= 5
            
            # Trend: slight upward slope over time
            trend_multiplier = 1.0 + (i / len(dates)) * 0.3
            
            # Weekend multiplier
            weekend_multiplier = 1.4 if is_weekend else 1.0
            
            # Random Noise
            noise = np.random.normal(1.0, 0.1)
            
            # Calculate final quantity
            qty = max(0, int(base_quantity * seasonality[month] * trend_multiplier * weekend_multiplier * noise))
            price = round(base_price * np.random.normal(1.0, 0.02), 2) # Slight price fluctuations
            
            is_anomaly = i in anomaly_indices
            if is_anomaly:
                # Inject anomaly: Massive volume spike or massive price drop
                if random.choice([True, False]):
                    qty = qty * random.randint(5, 10) # Viral trend
                else:
                    price = round(price * 0.3, 2) # 70% off pricing error
                    qty = qty * 3
                    
                anomalies_injected.append({
                    "product_id": prod_id,
                    "date": d.isoformat(),
                    "quantity": qty,
                    "price": price
                })
            
            # We bundle each day into a "batch" object matching the existing API ingest schema
            doc = {
                "sales": [
                    {
                        "product_id": prod_id,
                        "timestamp": d.isoformat(),
                        "quantity": qty,
                        "price": price,
                        "is_injected_anomaly": is_anomaly
                    }
                ],
                "transactions": [],
                "ingested_at": datetime.utcnow()
            }
            batches.append(doc)
            total_records += 1
            
            # Batch insert every 1000 records to save memory
            if len(batches) >= 1000:
                await db.retail_data.insert_many(batches)
                batches = []

    # Insert remaining
    if batches:
        await db.retail_data.insert_many(batches)
        
    print(f"✅ Successfully inserted {total_records} synthetic records.")
    print(f"⚠️ Injected {len(anomalies_injected)} anomalies for evaluation testing.")
    
    # Save anomalies to disk so we can evaluate Recall later
    pd.DataFrame(anomalies_injected).to_csv("ml/utils/true_anomalies.csv", index=False)
    print("💾 Saved true anomaly labels to ml/utils/true_anomalies.csv")
    
    await close_mongo_connection()

if __name__ == "__main__":
    asyncio.run(generate_synthetic_luxury_data())
