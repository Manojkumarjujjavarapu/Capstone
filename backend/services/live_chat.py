"""
Live Chat Service - WebSocket-based real-time messaging via polling fallback
Uses ticket-based messaging stored in MongoDB
"""
from datetime import datetime
from bson import ObjectId
from database import get_database


async def send_customer_message(ticket_id: str, user_id: str, user_name: str, message: str):
    """Customer sends a message in a live chat ticket"""
    db = get_database()
    
    msg = {
        "sender": user_name,
        "sender_id": user_id,
        "sender_role": "customer",
        "message": message,
        "timestamp": datetime.utcnow().isoformat()
    }
    
    try:
        result = await db.support_tickets.update_one(
            {"_id": ObjectId(ticket_id), "user_id": user_id},
            {
                "$push": {"messages": msg},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        return result.modified_count > 0
    except:
        return False


async def get_ticket_messages(ticket_id: str, user_id: str = None):
    """Get all messages for a ticket"""
    db = get_database()
    
    query = {"_id": ObjectId(ticket_id)}
    if user_id:
        query["user_id"] = user_id
    
    try:
        ticket = await db.support_tickets.find_one(query)
    except:
        return None
    
    if not ticket:
        return None
    
    return {
        "id": str(ticket["_id"]),
        "subject": ticket.get("subject", ""),
        "status": ticket.get("status", "open"),
        "messages": ticket.get("messages", []),
        "assigned_agent": ticket.get("assigned_agent")
    }
