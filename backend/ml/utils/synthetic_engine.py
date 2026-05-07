import pandas as pd
import numpy as np

def generate_product_demand(product, days=120):
    # Ensure safe dictionary access
    if not isinstance(product, dict):
        product_name = str(product)
        price = 100
    else:
        product_name = str(product.get("name", product.get("_id", "unknown")))
        price = product.get("price", 100)

    # Make seed deterministic based on product name
    np.random.seed(abs(hash(product_name)) % 100000)

    base_demand = np.random.randint(5, 30)
    trend = np.random.uniform(-0.05, 0.05)  # slight growth/decline

    data = []

    for i in range(days):
        date = pd.Timestamp.today() - pd.Timedelta(days=i)

        # Weekly seasonality
        seasonal = 1 + 0.3 * np.sin(2 * np.pi * i / 7)

        # Trend effect
        trend_factor = 1 + trend * i

        # Noise
        noise = np.random.normal(0, 3)

        demand = base_demand * seasonal * trend_factor + noise
        demand = max(0, int(demand))

        # Inject anomaly
        if np.random.rand() < 0.05:
            demand *= np.random.randint(2, 5)

        data.append({
            "date": date,
            "product": product_name,
            "price": price,
            "quantity": demand
        })

    return data


def generate_full_dataset(products):
    all_data = []

    for product in products:
        all_data.extend(generate_product_demand(product))

    df = pd.DataFrame(all_data)
    return df.sort_values("date")
