import pandas as pd

def explain_anomaly(df: pd.DataFrame, qty: float, price: float) -> list:
    """
    Generate human-readable reasons for why a data point was flagged as an anomaly.
    Compares the current point against the 7-day rolling average.
    """
    reasons = []
    
    if len(df) < 7:
        return ["Insufficient historical data to determine baseline deviation."]
        
    # Get last 7 days for rolling baseline
    recent_df = df.tail(7)
    
    avg_qty = recent_df['quantity'].mean()
    avg_price = recent_df['price'].mean()
    
    # 1. Quantity checks
    if avg_qty > 0:
        qty_ratio = qty / avg_qty
        if qty_ratio > 2.0:
            reasons.append(f"Sales quantity is {qty_ratio:.1f}x above the 7-day average.")
        elif qty_ratio < 0.2:
            reasons.append(f"Sales quantity dropped {100 - (qty_ratio*100):.0f}% below the 7-day average.")
    elif qty > 0:
        reasons.append("Sales surged after a period of zero volume.")
            
    # 2. Price checks
    if avg_price > 0:
        price_ratio = price / avg_price
        if price_ratio < 0.8:
            reasons.append(f"Price dropped {100 - (price_ratio*100):.0f}% below the rolling mean.")
        elif price_ratio > 1.2:
            reasons.append(f"Price spiked {(price_ratio - 1.0)*100:.0f}% above the rolling mean.")
            
    # 3. Revenue checks (implied)
    avg_rev = (recent_df['quantity'] * recent_df['price']).mean()
    curr_rev = qty * price
    if avg_rev > 0 and (curr_rev / avg_rev) > 3.0:
        reasons.append("Abnormal revenue surge detected.")
        
    if not reasons:
        reasons.append("Statistical deviation detected in multi-dimensional space (Isolation Forest boundary crossed).")
        
    return reasons
