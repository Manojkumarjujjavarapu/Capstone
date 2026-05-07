from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class Review(BaseModel):
    user_id: str
    user_name: str
    rating: int = Field(..., ge=1, le=5)
    comment: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ProductCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    description: str = Field(..., min_length=10)
    price: float = Field(..., gt=0)
    compare_price: Optional[float] = None
    category: str
    subcategory: Optional[str] = None
    brand: Optional[str] = None
    stock: int = Field(default=0, ge=0)
    images: List[str] = []
    tags: List[str] = []
    specifications: dict = {}

class ProductUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    compare_price: Optional[float] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    brand: Optional[str] = None
    stock: Optional[int] = None
    images: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    specifications: Optional[dict] = None

class ProductResponse(BaseModel):
    id: str
    title: str
    description: str
    price: float
    compare_price: Optional[float] = None
    category: str
    subcategory: Optional[str] = None
    brand: Optional[str] = None
    stock: int
    images: List[str] = []
    tags: List[str] = []
    specifications: dict = {}
    seller_id: str
    seller_name: str = ""
    avg_rating: float = 0
    num_reviews: int = 0
    reviews: List[Review] = []
    created_at: datetime
    updated_at: datetime

class ReviewCreate(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: str = ""
