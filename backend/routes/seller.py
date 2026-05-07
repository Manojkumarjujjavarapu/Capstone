from fastapi import APIRouter, HTTPException, Depends
from bson import ObjectId
from datetime import datetime
from middleware.auth import get_current_seller
from database import get_database

router = APIRouter(prefix="/api/seller", tags=["Seller"])

@router.get("/dashboard")
async def seller_dashboard(current_user: dict = Depends(get_current_seller)):
    db = get_database()
    seller_id = current_user["id"]
    
    # Get total products
    total_products = await db.products.count_documents({"seller_id": seller_id})
    
    # Get all orders containing seller's products
    seller_products = await db.products.find({"seller_id": seller_id}).to_list(length=1000)
    seller_product_ids = [str(p["_id"]) for p in seller_products]
    
    # Get orders that contain seller's products
    all_orders = await db.orders.find({}).to_list(length=10000)
    
    seller_orders = []
    total_revenue = 0
    for order in all_orders:
        for item in order.get("items", []):
            if item["product_id"] in seller_product_ids:
                seller_orders.append(order)
                total_revenue += item["price"] * item["quantity"]
                break
    
    total_orders = len(seller_orders)
    
    # Recent orders (last 5)
    recent_orders = sorted(seller_orders, key=lambda x: x.get("created_at", datetime.utcnow()), reverse=True)[:5]
    
    # Order status breakdown
    status_counts = {}
    for order in seller_orders:
        status = order.get("status", "pending")
        status_counts[status] = status_counts.get(status, 0) + 1
    
    # Low stock products
    low_stock = await db.products.find({"seller_id": seller_id, "stock": {"$lte": 5}}).to_list(length=10)
    
    return {
        "total_products": total_products,
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2),
        "status_counts": status_counts,
        "low_stock_products": [{
            "id": str(p["_id"]),
            "title": p["title"],
            "stock": p["stock"]
        } for p in low_stock],
        "recent_orders": [{
            "id": str(o["_id"]),
            "total": o["total"],
            "status": o["status"],
            "created_at": o.get("created_at", datetime.utcnow()).isoformat(),
            "items_count": len(o.get("items", []))
        } for o in recent_orders]
    }

@router.get("/products")
async def seller_products(current_user: dict = Depends(get_current_seller)):
    db = get_database()
    
    cursor = db.products.find({"seller_id": current_user["id"]}).sort("created_at", -1)
    products = await cursor.to_list(length=100)
    
    return {
        "products": [{
            "id": str(p["_id"]),
            "title": p["title"],
            "price": p["price"],
            "stock": p["stock"],
            "category": p["category"],
            "images": p.get("images", []),
            "avg_rating": round(sum(r["rating"] for r in p.get("reviews", [])) / len(p.get("reviews", [])), 1) if p.get("reviews") else 0,
            "num_reviews": len(p.get("reviews", [])),
            "created_at": p.get("created_at", datetime.utcnow())
        } for p in products]
    }

@router.get("/orders")
async def seller_orders(current_user: dict = Depends(get_current_seller)):
    db = get_database()
    seller_id = current_user["id"]
    
    # Get seller's product IDs
    seller_products = await db.products.find({"seller_id": seller_id}).to_list(length=1000)
    seller_product_ids = [str(p["_id"]) for p in seller_products]
    
    # Get all orders and filter
    all_orders = await db.orders.find({}).sort("created_at", -1).to_list(length=1000)
    
    seller_orders = []
    for order in all_orders:
        relevant_items = [item for item in order.get("items", []) if item["product_id"] in seller_product_ids]
        if relevant_items:
            seller_orders.append({
                "id": str(order["_id"]),
                "user_id": order["user_id"],
                "items": relevant_items,
                "total": sum(item["price"] * item["quantity"] for item in relevant_items),
                "status": order["status"],
                "shipping_address": order.get("shipping_address", {}),
                "created_at": order.get("created_at", datetime.utcnow()),
                "updated_at": order.get("updated_at", datetime.utcnow())
            })
    
    return {"orders": seller_orders}
