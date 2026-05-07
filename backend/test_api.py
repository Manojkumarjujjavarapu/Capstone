import asyncio
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_ml_endpoints():
    print("Testing GET /api/ml/models/status...")
    res = client.get("/api/ml/models/status")
    print(res.json())
    
    print("\nTesting GET /api/ml/models/compare...")
    res = client.get("/api/ml/models/compare")
    print(res.json())
    
    print("\nTesting POST /api/ml/predict...")
    res = client.post("/api/ml/predict", json={"product_id": "global_baseline", "context": "None"})
    print(res.json())

if __name__ == "__main__":
    test_ml_endpoints()
