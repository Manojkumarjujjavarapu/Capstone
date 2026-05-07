MIN_RECORDS = 30

def is_data_sufficient(df):
    return df is not None and not df.empty and len(df) >= MIN_RECORDS
