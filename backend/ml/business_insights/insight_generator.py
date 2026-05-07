def generate_business_insights(forecast_dict: dict, anomaly_dict: dict) -> list:
    """
    Translates raw ML outputs (predictions, confidence intervals, anomaly scores) 
    into actionable business intelligence.
    """
    insights = []
    
    # 1. Forecast Insights
    forecast = forecast_dict.get("forecast", [])
    if forecast and len(forecast) > 1:
        start_val = forecast[0]
        end_val = forecast[-1]
        
        if start_val > 0:
            growth = ((end_val - start_val) / start_val) * 100
            
            if growth > 15:
                insights.append(f"High-demand prediction: Expected volume growth of {growth:.1f}% over the forecast period. Recommend increasing inventory proactively.")
            elif growth < -15:
                insights.append(f"Demand decay alert: Volume expected to drop by {abs(growth):.1f}%. Consider running promotional campaigns.")
                
    # 2. Confidence Interval Insights
    upper = forecast_dict.get("confidence_upper", [])
    lower = forecast_dict.get("confidence_lower", [])
    if upper and lower and forecast:
        spread = upper[0] - lower[0]
        if spread > (forecast[0] * 1.5):
            insights.append("High volatility expected: The confidence intervals are extremely wide, indicating unpredictable market conditions. Maintain flexible stock levels.")
            
    # 3. Anomaly Insights
    if anomaly_dict.get("is_anomaly"):
        reasons = anomaly_dict.get("reasons", [])
        if any("Price dropped" in r for r in reasons):
            insights.append("CRITICAL: Severe price drop detected. Audit pricing algorithms immediately to prevent revenue leakage.")
        if any("surged" in r for r in reasons) or any("above" in r for r in reasons):
            insights.append("Viral sales event detected! Capitalize by increasing ad spend and ensuring supply chain readiness.")
            
    if not insights:
        insights.append("Market conditions are stable with no immediate actionable alerts.")
        
    return insights
