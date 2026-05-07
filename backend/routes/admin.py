"""
Admin API Routes - Analytics, Tickets, User Management
"""
from fastapi import APIRouter, HTTPException, Depends
from bson import ObjectId
from datetime import datetime, timedelta
from middleware.auth import get_current_user
from database import get_database
from models.chat import SupportTicketUpdate

router = APIRouter(prefix="/api/admin", tags=["Admin"])


async def get_current_admin(current_user: dict = Depends(get_current_user)):
    """Verify user is admin"""
    if current_user.get("role") not in ["admin", "seller"]:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


@router.get("/analytics")
async def get_analytics(current_user: dict = Depends(get_current_admin)):
    """Get platform analytics"""
    db = get_database()
    
    # Total counts
    total_users = await db.users.count_documents({})
    total_products = await db.products.count_documents({})
    total_orders = await db.orders.count_documents({})
    total_chats = await db.chat_messages.count_documents({})
    total_tickets = await db.support_tickets.count_documents({})
    
    # Revenue
    orders = await db.orders.find({}).to_list(length=100000)
    total_revenue = sum(o.get("total", 0) for o in orders)
    
    # Orders by status
    order_statuses = {}
    for order in orders:
        status = order.get("status", "pending")
        order_statuses[status] = order_statuses.get(status, 0) + 1
    
    # Recent 7 days orders
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_orders = [o for o in orders if o.get("created_at", datetime.utcnow()) > seven_days_ago]
    
    # Daily order counts for chart
    daily_orders = {}
    for order in recent_orders:
        day = order.get("created_at", datetime.utcnow()).strftime("%Y-%m-%d")
        daily_orders[day] = daily_orders.get(day, 0) + 1
    
    # User role breakdown
    customers = await db.users.count_documents({"role": "customer"})
    sellers = await db.users.count_documents({"role": "seller"})
    admins = await db.users.count_documents({"role": "admin"})
    
    return {
        "total_users": total_users,
        "total_products": total_products,
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2),
        "total_chats": total_chats,
        "total_tickets": total_tickets,
        "order_statuses": order_statuses,
        "daily_orders": daily_orders,
        "user_breakdown": {"customers": customers, "sellers": sellers, "admins": admins},
        "recent_orders_count": len(recent_orders)
    }


@router.get("/chat-analytics")
async def get_chat_analytics(current_user: dict = Depends(get_current_admin)):
    """Get chatbot-specific analytics"""
    db = get_database()
    
    total_chats = await db.chat_messages.count_documents({})
    
    # Sentiment breakdown
    positive = await db.chat_messages.count_documents({"sentiment": "positive"})
    neutral = await db.chat_messages.count_documents({"sentiment": "neutral"})
    negative = await db.chat_messages.count_documents({"sentiment": "negative"})
    
    # Intent breakdown
    pipeline = [
        {"$group": {"_id": "$intent", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    intent_counts = {}
    async for doc in db.chat_messages.aggregate(pipeline):
        if doc["_id"]:
            intent_counts[doc["_id"]] = doc["count"]
    
    # Feedback stats
    positive_feedback = await db.chat_messages.count_documents({"feedback": "positive"})
    negative_feedback = await db.chat_messages.count_documents({"feedback": "negative"})
    total_feedback = positive_feedback + negative_feedback
    resolution_rate = round((positive_feedback / total_feedback * 100), 1) if total_feedback > 0 else 0
    
    # Unique users who chatted
    unique_users_pipeline = [
        {"$group": {"_id": "$user_id"}},
        {"$count": "total"}
    ]
    unique_users_result = await db.chat_messages.aggregate(unique_users_pipeline).to_list(length=1)
    unique_chatters = unique_users_result[0]["total"] if unique_users_result else 0
    
    # Recent 7 days chat volume
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_chats = await db.chat_messages.count_documents({"created_at": {"$gte": seven_days_ago}})
    
    return {
        "total_chats": total_chats,
        "sentiment": {"positive": positive, "neutral": neutral, "negative": negative},
        "intents": intent_counts,
        "feedback": {"positive": positive_feedback, "negative": negative_feedback, "resolution_rate": resolution_rate},
        "unique_chatters": unique_chatters,
        "recent_chats": recent_chats
    }


@router.get("/tickets")
async def get_tickets(status: str = None, current_user: dict = Depends(get_current_admin)):
    """Get all support tickets"""
    db = get_database()
    
    query = {}
    if status:
        query["status"] = status
    
    cursor = db.support_tickets.find(query).sort("created_at", -1)
    tickets = await cursor.to_list(length=100)
    
    return {
        "tickets": [{
            "id": str(t["_id"]),
            "user_id": t["user_id"],
            "user_name": t.get("user_name", "Customer"),
            "user_email": t.get("user_email", ""),
            "subject": t["subject"],
            "description": t.get("description", ""),
            "priority": t.get("priority", "medium"),
            "status": t.get("status", "open"),
            "assigned_agent": t.get("assigned_agent"),
            "messages_count": len(t.get("messages", [])),
            "created_at": t.get("created_at", datetime.utcnow()).isoformat(),
            "updated_at": t.get("updated_at", datetime.utcnow()).isoformat()
        } for t in tickets]
    }


@router.get("/tickets/{ticket_id}")
async def get_ticket(ticket_id: str, current_user: dict = Depends(get_current_admin)):
    """Get detailed ticket info"""
    db = get_database()
    
    try:
        ticket = await db.support_tickets.find_one({"_id": ObjectId(ticket_id)})
    except:
        raise HTTPException(status_code=400, detail="Invalid ticket ID")
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    return {
        "id": str(ticket["_id"]),
        "user_id": ticket["user_id"],
        "user_name": ticket.get("user_name", "Customer"),
        "user_email": ticket.get("user_email", ""),
        "subject": ticket["subject"],
        "description": ticket.get("description", ""),
        "priority": ticket.get("priority", "medium"),
        "status": ticket.get("status", "open"),
        "assigned_agent": ticket.get("assigned_agent"),
        "chat_history": ticket.get("chat_history", []),
        "messages": ticket.get("messages", []),
        "created_at": ticket.get("created_at", datetime.utcnow()).isoformat(),
        "updated_at": ticket.get("updated_at", datetime.utcnow()).isoformat()
    }


@router.put("/tickets/{ticket_id}")
async def update_ticket(ticket_id: str, data: SupportTicketUpdate, current_user: dict = Depends(get_current_admin)):
    """Update a support ticket"""
    db = get_database()
    
    update_fields = {}
    if data.status is not None:
        update_fields["status"] = data.status
    if data.assigned_agent is not None:
        update_fields["assigned_agent"] = data.assigned_agent
    if data.priority is not None:
        update_fields["priority"] = data.priority
    
    if not update_fields:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    update_fields["updated_at"] = datetime.utcnow()
    
    try:
        result = await db.support_tickets.update_one(
            {"_id": ObjectId(ticket_id)},
            {"$set": update_fields}
        )
    except:
        raise HTTPException(status_code=400, detail="Invalid ticket ID")
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    return {"message": "Ticket updated successfully"}


@router.post("/tickets/{ticket_id}/message")
async def add_ticket_message(ticket_id: str, message: dict, current_user: dict = Depends(get_current_admin)):
    """Add a message to a support ticket (live chat)"""
    db = get_database()
    
    msg = {
        "sender": current_user.get("name", "Agent"),
        "sender_id": current_user["id"],
        "sender_role": "agent",
        "message": message.get("message", ""),
        "timestamp": datetime.utcnow().isoformat()
    }
    
    try:
        result = await db.support_tickets.update_one(
            {"_id": ObjectId(ticket_id)},
            {
                "$push": {"messages": msg},
                "$set": {"updated_at": datetime.utcnow(), "status": "in_progress"}
            }
        )
    except:
        raise HTTPException(status_code=400, detail="Invalid ticket ID")
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    return {"message": "Message sent", "data": msg}


@router.get("/users")
async def get_users(current_user: dict = Depends(get_current_admin)):
    """Get all users"""
    db = get_database()
    
    cursor = db.users.find({}).sort("created_at", -1)
    users = await cursor.to_list(length=1000)
    
    return {
        "users": [{
            "id": str(u["_id"]),
            "name": u["name"],
            "email": u["email"],
            "role": u["role"],
            "created_at": u.get("created_at", datetime.utcnow()).isoformat()
        } for u in users]
    }
