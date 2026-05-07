from fastapi import APIRouter, HTTPException, Depends
from bson import ObjectId
from datetime import datetime
from models.order import OrderCreate, OrderResponse, OrderStatusUpdate
from middleware.auth import get_current_user
from database import get_database

router = APIRouter(prefix="/api/orders", tags=["Orders"])

def order_to_response(order: dict) -> dict:
    return {
        "id": str(order["_id"]),
        "user_id": order["user_id"],
        "items": order["items"],
        "shipping_address": order["shipping_address"],
        "payment_info": order["payment_info"],
        "total": order["total"],
        "status": order["status"],
        "created_at": order.get("created_at", datetime.utcnow()),
        "updated_at": order.get("updated_at", datetime.utcnow())
    }

@router.post("")
async def create_order(order_data: OrderCreate, current_user: dict = Depends(get_current_user)):
    db = get_database()
    
    # Validate products and check stock
    for item in order_data.items:
        try:
            product = await db.products.find_one({"_id": ObjectId(item.product_id)})
        except:
            raise HTTPException(status_code=400, detail=f"Invalid product ID: {item.product_id}")
        
        if not product:
            raise HTTPException(status_code=404, detail=f"Product not found: {item.product_id}")
        
        if product["stock"] < item.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for {product['title']}")
    
    # Create order
    order_doc = {
        "user_id": current_user["id"],
        "items": [item.dict() for item in order_data.items],
        "shipping_address": order_data.shipping_address.dict(),
        "payment_info": order_data.payment_info.dict(),
        "total": order_data.total,
        "status": "confirmed",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.orders.insert_one(order_doc)
    order_doc["_id"] = result.inserted_id
    
    # Update stock for each product
    for item in order_data.items:
        await db.products.update_one(
            {"_id": ObjectId(item.product_id)},
            {"$inc": {"stock": -item.quantity}}
        )
    
    # Clear user's cart
    await db.cart.delete_one({"user_id": current_user["id"]})
    
    return order_to_response(order_doc)

@router.get("")
async def get_user_orders(current_user: dict = Depends(get_current_user)):
    db = get_database()
    
    cursor = db.orders.find({"user_id": current_user["id"]}).sort("created_at", -1)
    orders = await cursor.to_list(length=100)
    
    return {"orders": [order_to_response(o) for o in orders]}

@router.get("/{order_id}")
async def get_order(order_id: str, current_user: dict = Depends(get_current_user)):
    db = get_database()
    
    try:
        order = await db.orders.find_one({"_id": ObjectId(order_id)})
    except:
        raise HTTPException(status_code=400, detail="Invalid order ID")
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order["user_id"] != current_user["id"] and current_user.get("role") != "seller":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return order_to_response(order)

@router.put("/{order_id}/status")
async def update_order_status(order_id: str, status_data: OrderStatusUpdate, current_user: dict = Depends(get_current_user)):
    db = get_database()
    
    try:
        order = await db.orders.find_one({"_id": ObjectId(order_id)})
    except:
        raise HTTPException(status_code=400, detail="Invalid order ID")
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    await db.orders.update_one(
        {"_id": ObjectId(order_id)},
        {"$set": {"status": status_data.status, "updated_at": datetime.utcnow()}}
    )
    
    updated = await db.orders.find_one({"_id": ObjectId(order_id)})
    return order_to_response(updated)
