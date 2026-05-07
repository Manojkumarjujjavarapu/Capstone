from ml.utils.synthetic_engine import generate_full_dataset
import pandas as pd

def ensure_rich_dataset(real_df, products):
    if real_df is None or len(real_df) < 30:
        synthetic_df = generate_full_dataset(products)

        if real_df is None or len(real_df) == 0:
            return synthetic_df

        return synthetic_df  # prioritize synthetic for consistency

    return real_df
