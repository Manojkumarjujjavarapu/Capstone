from fastapi import APIRouter, HTTPException, Depends, Query
from bson import ObjectId
from datetime import datetime
from typing import Optional, List
from models.product import ProductCreate, ProductUpdate, ProductResponse, ReviewCreate
from middleware.auth import get_current_user, get_current_seller, get_optional_user
from database import get_database

router = APIRouter(prefix="/api/products", tags=["Products"])

def product_to_response(product: dict) -> dict:
    reviews = product.get("reviews", [])
    avg_rating = 0
    if reviews:
        avg_rating = sum(r["rating"] for r in reviews) / len(reviews)
    
    return {
        "id": str(product["_id"]),
        "title": product["title"],
        "description": product["description"],
        "price": product["price"],
        "compare_price": product.get("compare_price"),
        "category": product["category"],
        "subcategory": product.get("subcategory"),
        "brand": product.get("brand"),
        "stock": product["stock"],
        "images": product.get("images", []),
        "tags": product.get("tags", []),
        "specifications": product.get("specifications", {}),
        "seller_id": product["seller_id"],
        "seller_name": product.get("seller_name", ""),
        "avg_rating": round(avg_rating, 1),
        "num_reviews": len(reviews),
        "reviews": reviews,
        "created_at": product.get("created_at", datetime.utcnow()),
        "updated_at": product.get("updated_at", datetime.utcnow())
    }

@router.get("")
async def get_products(
    category: Optional[str] = None,
    search: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    sort: Optional[str] = "newest",
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=12, ge=1, le=50)
):
    db = get_database()
    query = {}
    
    if category:
        query["category"] = category
    
    if search:
        query["$text"] = {"$search": search}
    
    if min_price is not None or max_price is not None:
        price_filter = {}
        if min_price is not None:
            price_filter["$gte"] = min_price
        if max_price is not None:
            price_filter["$lte"] = max_price
        query["price"] = price_filter
    
    # Sort options
    sort_field = {"newest": [("created_at", -1)], "price_low": [("price", 1)], "price_high": [("price", -1)], "popular": [("num_reviews", -1)]}
    sort_option = sort_field.get(sort, [("created_at", -1)])
    
    skip = (page - 1) * limit
    total = await db.products.count_documents(query)
    
    cursor = db.products.find(query).sort(sort_option).skip(skip).limit(limit)
    products = await cursor.to_list(length=limit)
    
    return {
        "products": [product_to_response(p) for p in products],
        "total": total,
        "page": page,
        "pages": (total + limit - 1) // limit
    }

@router.get("/categories")
async def get_categories():
    db = get_database()
    categories = await db.products.distinct("category")
    return {"categories": categories}

@router.get("/{product_id}")
async def get_product(product_id: str):
    db = get_database()
    try:
        product = await db.products.find_one({"_id": ObjectId(product_id)})
    except:
        raise HTTPException(status_code=400, detail="Invalid product ID")
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return product_to_response(product)

@router.post("")
async def create_product(product_data: ProductCreate, current_user: dict = Depends(get_current_seller)):
    db = get_database()
    
    product_doc = {
        **product_data.dict(),
        "seller_id": current_user["id"],
        "seller_name": current_user["name"],
        "reviews": [],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.products.insert_one(product_doc)
    product_doc["_id"] = result.inserted_id
    
    return product_to_response(product_doc)

@router.put("/{product_id}")
async def update_product(product_id: str, update_data: ProductUpdate, current_user: dict = Depends(get_current_seller)):
    db = get_database()
    
    product = await db.products.find_one({"_id": ObjectId(product_id)})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    if product["seller_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized to update this product")
    
    update_fields = {k: v for k, v in update_data.dict().items() if v is not None}
    if update_fields:
        update_fields["updated_at"] = datetime.utcnow()
        await db.products.update_one(
            {"_id": ObjectId(product_id)},
            {"$set": update_fields}
        )
    
    updated = await db.products.find_one({"_id": ObjectId(product_id)})
    return product_to_response(updated)

@router.delete("/{product_id}")
async def delete_product(product_id: str, current_user: dict = Depends(get_current_seller)):
    db = get_database()
    
    product = await db.products.find_one({"_id": ObjectId(product_id)})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    if product["seller_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized to delete this product")
    
    await db.products.delete_one({"_id": ObjectId(product_id)})
    return {"message": "Product deleted successfully"}

@router.post("/{product_id}/reviews")
async def add_review(product_id: str, review_data: ReviewCreate, current_user: dict = Depends(get_current_user)):
    db = get_database()
    
    product = await db.products.find_one({"_id": ObjectId(product_id)})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    review = {
        "user_id": current_user["id"],
        "user_name": current_user["name"],
        "rating": review_data.rating,
        "comment": review_data.comment,
        "created_at": datetime.utcnow()
    }
    
    await db.products.update_one(
        {"_id": ObjectId(product_id)},
        {"$push": {"reviews": review}}
    )
    
    return {"message": "Review added successfully"}
