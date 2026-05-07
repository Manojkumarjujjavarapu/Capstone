from pydantic import BaseModel, Field
from typing import List

class CartItem(BaseModel):
    product_id: str
    title: str
    price: float
    quantity: int = Field(default=1, ge=1)
    image: str = ""

class CartAddItem(BaseModel):
    product_id: str
    quantity: int = Field(default=1, ge=1)

class CartUpdateItem(BaseModel):
    quantity: int = Field(..., ge=0)

class CartResponse(BaseModel):
    id: str
    user_id: str
    items: List[CartItem] = []
    total: float = 0
