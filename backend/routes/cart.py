from fastapi import APIRouter, HTTPException, Depends
from bson import ObjectId
from models.cart import CartAddItem, CartUpdateItem, CartResponse
from middleware.auth import get_current_user
from database import get_database

router = APIRouter(prefix="/api/cart", tags=["Cart"])

@router.get("")
async def get_cart(current_user: dict = Depends(get_current_user)):
    db = get_database()
    cart = await db.cart.find_one({"user_id": current_user["id"]})
    
    if not cart:
        return {"id": "", "user_id": current_user["id"], "items": [], "total": 0}
    
    total = sum(item["price"] * item["quantity"] for item in cart.get("items", []))
    
    return {
        "id": str(cart["_id"]),
        "user_id": current_user["id"],
        "items": cart.get("items", []),
        "total": round(total, 2)
    }

@router.post("/add")
async def add_to_cart(item_data: CartAddItem, current_user: dict = Depends(get_current_user)):
    db = get_database()
    
    # Fetch product details
    try:
        product = await db.products.find_one({"_id": ObjectId(item_data.product_id)})
    except:
        raise HTTPException(status_code=400, detail="Invalid product ID")
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    if product["stock"] < item_data.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    
    cart_item = {
        "product_id": item_data.product_id,
        "title": product["title"],
        "price": product["price"],
        "quantity": item_data.quantity,
        "image": product["images"][0] if product.get("images") else ""
    }
    
    cart = await db.cart.find_one({"user_id": current_user["id"]})
    
    if cart:
        # Check if product already in cart
        existing_idx = None
        for idx, item in enumerate(cart.get("items", [])):
            if item["product_id"] == item_data.product_id:
                existing_idx = idx
                break
        
        if existing_idx is not None:
            await db.cart.update_one(
                {"user_id": current_user["id"], f"items.product_id": item_data.product_id},
                {"$inc": {f"items.$.quantity": item_data.quantity}}
            )
        else:
            await db.cart.update_one(
                {"user_id": current_user["id"]},
                {"$push": {"items": cart_item}}
            )
    else:
        await db.cart.insert_one({
            "user_id": current_user["id"],
            "items": [cart_item]
        })
    
    return {"message": "Item added to cart"}

@router.put("/update/{product_id}")
async def update_cart_item(product_id: str, update_data: CartUpdateItem, current_user: dict = Depends(get_current_user)):
    db = get_database()
    
    if update_data.quantity == 0:
        await db.cart.update_one(
            {"user_id": current_user["id"]},
            {"$pull": {"items": {"product_id": product_id}}}
        )
        return {"message": "Item removed from cart"}
    
    await db.cart.update_one(
        {"user_id": current_user["id"], "items.product_id": product_id},
        {"$set": {"items.$.quantity": update_data.quantity}}
    )
    
    return {"message": "Cart updated"}

@router.delete("/remove/{product_id}")
async def remove_from_cart(product_id: str, current_user: dict = Depends(get_current_user)):
    db = get_database()
    
    await db.cart.update_one(
        {"user_id": current_user["id"]},
        {"$pull": {"items": {"product_id": product_id}}}
    )
    
    return {"message": "Item removed from cart"}

@router.delete("/clear")
async def clear_cart(current_user: dict = Depends(get_current_user)):
    db = get_database()
    await db.cart.delete_one({"user_id": current_user["id"]})
    return {"message": "Cart cleared"}
