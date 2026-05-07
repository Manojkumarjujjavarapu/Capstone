from ml.utils.pro_synthetic_engine import generate_enterprise_dataset
import pandas as pd

def enforce_rich_data(real_df, products):
    synthetic_df = generate_enterprise_dataset(products)
    
    if real_df is None or len(real_df) == 0:
        return synthetic_df
        
    # Append the synthetic data to the existing real data
    # Ensure they have consistent timestamp/date handling
    if 'timestamp' in real_df.columns and 'date' not in real_df.columns:
        real_df = real_df.rename(columns={'timestamp': 'date'})
        
    if 'product_id' in real_df.columns and 'product' not in real_df.columns:
        real_df = real_df.rename(columns={'product_id': 'product'})
        
    # Fill in any missing "rich" columns for the real data so concat is clean
    if 'discount' not in real_df.columns:
        real_df['discount'] = 0.0
    if 'marketing_spend' not in real_df.columns:
        real_df['marketing_spend'] = 0.0
    if 'revenue' not in real_df.columns:
        real_df['revenue'] = real_df['quantity'] * real_df.get('price', 100.0)
    if 'is_anomaly' not in real_df.columns:
        real_df['is_anomaly'] = False
        
    # Combine and sort by date
    combined_df = pd.concat([real_df, synthetic_df], ignore_index=True)
    combined_df['date'] = pd.to_datetime(combined_df['date'])
    return combined_df.sort_values('date')
