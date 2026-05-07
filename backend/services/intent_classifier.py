ML_KEYWORDS = ["forecast", "demand", "prediction", "trend", "anomaly", "spike"]

def classify_intent(query: str):
    q = query.lower()

    if any(k in q for k in ML_KEYWORDS):
        return "ml"

    return "general"
