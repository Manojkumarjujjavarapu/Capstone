import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

CATEGORIES = {
    "Luxury Watches": {
        "base_price": (5000, 50000),
        "base_quantity": (1, 5)
    },
    "Luxury Bags": {
        "base_price": (2000, 15000),
        "base_quantity": (2, 10)
    },
    "Sneakers": {
        "base_price": (300, 3000),
        "base_quantity": (5, 30)
    },
    "Perfumes": {
        "base_price": (100, 1000),
        "base_quantity": (10, 50)
    }
}

BRANDS = [
    "Rolex",
    "Gucci",
    "Louis Vuitton",
    "Nike",
    "Adidas",
    "Chanel",
    "Dior",
    "Prada"
]

PAYMENT_METHODS = [
    "Credit Card",
    "UPI",
    "PayPal",
    "Net Banking"
]

REGIONS = [
    "Hyderabad",
    "Mumbai",
    "Delhi",
    "Bangalore",
    "Chennai"
]


def season_multiplier(month):
    if month in [11]:
        return 1.5
    elif month in [12]:
        return 2.0
    elif month in [1]:
        return 1.3
    return 1.0


def generate_synthetic_retail_data(
    days=730,
    records_per_day=150,
    save_path="backend/data/retail_data.csv"
):

    np.random.seed(42)
    random.seed(42)

    start_date = datetime.now() - timedelta(days=days)

    data = []

    for day in range(days):

        current_date = start_date + timedelta(days=day)

        month = current_date.month
        day_of_week = current_date.weekday()

        seasonal_boost = season_multiplier(month)

        weekend_boost = 1.3 if day_of_week >= 5 else 1.0

        for _ in range(records_per_day):

            category = random.choice(list(CATEGORIES.keys()))

            config = CATEGORIES[category]

            brand = random.choice(BRANDS)

            base_price = random.randint(
                config["base_price"][0],
                config["base_price"][1]
            )

            quantity = random.randint(
                config["base_quantity"][0],
                config["base_quantity"][1]
            )

            quantity = int(
                quantity *
                seasonal_boost *
                weekend_boost
            )

            discount = random.choice([0, 5, 10, 15, 20, 30])

            if discount > 0:
                quantity = int(quantity * (1 + discount / 100))

            stock = random.randint(20, 500)

            rating = round(random.uniform(3.5, 5.0), 1)

            review_count = random.randint(0, 5000)

            shipping_cost = round(random.uniform(50, 500), 2)

            marketing_spend = round(random.uniform(1000, 50000), 2)

            # Viral spike anomaly
            anomaly = 0

            if random.random() < 0.003:
                quantity *= random.randint(5, 20)
                anomaly = 1

            # Price anomaly
            if random.random() < 0.002:
                base_price *= random.uniform(0.3, 0.6)
                anomaly = 1

            # Stock failure anomaly
            if random.random() < 0.001:
                quantity = 0
                anomaly = 1

            profit_margin = round(
                base_price * random.uniform(0.15, 0.45),
                2
            )

            row = {
                "timestamp": current_date,
                "category": category,
                "brand": brand,
                "quantity": quantity,
                "price": round(base_price, 2),
                "discount": discount,
                "stock": stock,
                "rating": rating,
                "review_count": review_count,
                "shipping_cost": shipping_cost,
                "marketing_spend": marketing_spend,
                "profit_margin": profit_margin,
                "payment_method": random.choice(PAYMENT_METHODS),
                "region": random.choice(REGIONS),
                "is_anomaly": anomaly
            }

            data.append(row)

    df = pd.DataFrame(data)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    df.to_csv(save_path, index=False)

    print(f"Generated dataset with {len(df)} rows")

    return df


if __name__ == "__main__":
    generate_synthetic_retail_data()
