import pandas as pd
from ml.utils.data_profiler import is_data_sufficient
from ml.utils.synthetic_generator import generate_synthetic_sales

def auto_augment(real_df, products):
    if is_data_sufficient(real_df):
        return real_df

    synthetic_df = generate_synthetic_sales(products)

    if real_df is None or real_df.empty:
        return synthetic_df

    return pd.concat([real_df, synthetic_df], ignore_index=True).sort_values("timestamp")
