from pydantic import BaseModel, Field
from typing import List, Dict, Any
from datetime import datetime

class SaleItem(BaseModel):
    product_id: str = "unknown"
    timestamp: Any = None
    quantity: float = Field(..., ge=0)
    price: float = Field(..., ge=0)
    
    class Config:
        extra = "allow"

class DataIngestRequest(BaseModel):
    sales: List[SaleItem] = Field(..., min_length=1)
    transactions: List[Dict[str, Any]] = []

class PredictRequest(BaseModel):
    product_id: str
    timestamp: datetime

class AgentQueryRequest(BaseModel):
    query: str
    role: str = "customer"
