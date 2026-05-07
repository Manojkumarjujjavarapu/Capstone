import json
from services.ai_config import init_ai

try:
    init_ai()
    from services.ai_config import product_collection
    count = product_collection.count()
    print(f"RAG Working! Count: {count}")
except Exception as e:
    print(f"RAG Error: {e}")
