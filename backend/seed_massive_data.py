import asyncio
import sys
import os

# Add backend dir to python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import get_database, connect_to_mongo
from ml.utils.pro_synthetic_engine import generate_enterprise_dataset
from datetime import datetime

async def seed_massive_data():
    await connect_to_mongo()
    db = get_database()
    print("Fetching products from MongoDB...")
    products = await db.products.find({}).to_list(length=1000)
    
    if not products:
        print("No products found. Creating fallback product...")
        products = [{"_id": "global_baseline", "name": "global_baseline", "price": 100}]
        
    print(f"Found {len(products)} products. Generating 5 years of rich enterprise data (this may take a few seconds)...")
    df = generate_enterprise_dataset(products)
    
    print(f"Generated {len(df)} statistical records. Dropping old sparse retail_data collection...")
    await db.retail_data.drop()
    
    print("Formatting payload for MongoDB injection...")
    records = df.to_dict('records')
    
    batch_size = 10000
    total_inserted = 0
    
    for i in range(0, len(records), batch_size):
        chunk = records[i:i+batch_size]
        
        sales = []
        for row in chunk:
            sales.append({
                "product_id": str(row["product"]),
                "timestamp": row["date"],
                "quantity": float(row["quantity"]),
                "price": float(row["price"]),
                "is_anomaly": bool(row.get("is_anomaly", False)),
                "discount": float(row.get("discount", 0.0)),
                "marketing_spend": float(row.get("marketing_spend", 0.0)),
                "revenue": float(row.get("revenue", 0.0))
            })
            
        doc = {
            "batch_id": f"enterprise_seed_{i}",
            "ingested_at": datetime.utcnow(),
            "sales": sales
        }
        
        await db.retail_data.insert_one(doc)
        total_inserted += len(sales)
        print(f"Successfully inserted {total_inserted} / {len(records)} records...")
        
    print("✅ MASSIVE SEED COMPLETE! Your database is now a true Enterprise Data Warehouse.")

if __name__ == "__main__":
    asyncio.run(seed_massive_data())
