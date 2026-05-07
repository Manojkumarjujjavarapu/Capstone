import pandas as pd
import numpy as np

def generate_synthetic_sales(products, days=120):
    np.random.seed(42)  # deterministic for consistency
    data = []

    for product in products:
        if not product:
            continue
            
        base = np.random.randint(5, 25)
        
        # Use str(product["_id"]) if it's a dict from MongoDB
        product_id = str(product.get("_id", "unknown")) if isinstance(product, dict) else product

        for i in range(days):
            date = pd.Timestamp.today() - pd.Timedelta(days=i)

            weekly_pattern = 1 + 0.3 * np.sin(i / 7)
            noise = np.random.normal(0, 3)

            demand = max(0, int(base * weekly_pattern + noise))

            # Inject anomaly
            if np.random.rand() < 0.05:
                demand *= np.random.randint(2, 4)

            data.append({
                "timestamp": date,  # matches existing schema
                "product_id": product_id,
                "price": product.get("price", 100) if isinstance(product, dict) else 100,
                "quantity": demand
            })

    df = pd.DataFrame(data)
    if not df.empty:
        df = df.sort_values("timestamp")
    return df
