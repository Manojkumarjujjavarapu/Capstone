import pandas as pd
import numpy as np

def generate_realistic_demand(product, days=1825):
    # Ensure safe dictionary access
    if not isinstance(product, dict):
        product_name = str(product)
        price = 100
    else:
        product_name = str(product.get("name", product.get("_id", "unknown")))
        price = product.get("price", 100)

    np.random.seed(abs(hash(product_name)) % 100000)

    base = np.random.randint(10, 50)
    trend = np.random.uniform(-0.02, 0.05)
    weekend_boost = np.random.uniform(1.1, 1.5)

    data = []

    for i in range(days):
        date = pd.Timestamp.today() - pd.Timedelta(days=i)

        # Weekly seasonality
        weekday = date.weekday()
        seasonal = weekend_boost if weekday >= 5 else 1.0

        # Trend growth
        trend_factor = 1 + trend * i

        # Event simulation (sale spikes)
        event = 1
        if np.random.rand() < 0.1:
            event = np.random.uniform(1.5, 3.0)

        # Noise
        noise = np.random.normal(0, 5)

        demand = base * seasonal * trend_factor * event + noise
        demand = max(0, int(demand))

        # Inject anomaly (rare)
        anomaly_flag = False
        if np.random.rand() < 0.03:
            demand *= np.random.randint(2, 4)
            anomaly_flag = True
            
        # Other required ML features
        discount = round(np.random.uniform(0.1, 0.4), 2) if event > 1 else 0.0
        marketing_spend = round(np.random.uniform(500, 2000), 2) if event > 1 else round(np.random.uniform(50, 200), 2)
        revenue = demand * (price * (1 - discount))

        data.append({
            "date": date,
            "product": product_name,
            "price": price,
            "quantity": demand,
            "is_anomaly": anomaly_flag,
            "discount": discount,
            "marketing_spend": marketing_spend,
            "revenue": revenue
        })

    return data


def generate_enterprise_dataset(products):
    dataset = []

    for product in products:
        dataset.extend(generate_realistic_demand(product))

    df = pd.DataFrame(dataset)
    return df.sort_values("date")
