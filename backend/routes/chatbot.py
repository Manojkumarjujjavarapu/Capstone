"""
Chatbot API Routes
"""
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from bson import ObjectId
from datetime import datetime
from pydantic import BaseModel
import httpx

from models.chat import ChatMessageCreate, ChatFeedback, SupportTicketCreate
from middleware.auth import get_current_user, get_optional_user
from database import get_database
from config import settings
from services.chatbot_service import generate_response, save_chat_message, get_chat_history

class TTSRequest(BaseModel):
    text: str

router = APIRouter(prefix="/api/chat", tags=["Chatbot"])


@router.post("")
async def chat(data: ChatMessageCreate, current_user: dict | None = Depends(get_optional_user)):
    """Send message to AI chatbot"""
    user_id = current_user["id"] if current_user else None
    role = current_user.get("role", "customer") if current_user else "customer"
    
    # Get recent chat history for context
    history = await get_chat_history(user_id, limit=6) if user_id else []
    
    # Generate AI response
    result = await generate_response(
        user_id=user_id,
        message=data.message,
        role=role,
        chat_history=history
    )
    
    # Save to database (only if user is logged in)
    message_id = None
    if user_id:
        message_id = await save_chat_message(
            user_id=user_id,
            message=data.message,
            response=result["response"],
            intent=result["intent"],
            sentiment=result["sentiment"],
            products=result.get("products", [])
        )
    else:
        # Generate a fake ID for anonymous users so frontend doesn't break
        message_id = str(ObjectId())
    
    return {
        "id": message_id,
        "response": result["response"],
        "intent": result["intent"],
        "sentiment": result["sentiment"],
        "needs_escalation": result.get("needs_escalation", False),
        "products": result.get("products", []),
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/history")
async def chat_history(current_user: dict = Depends(get_current_user)):
    """Get user's chat history"""
    history = await get_chat_history(current_user["id"], limit=50)
    return {"messages": history}


@router.post("/feedback")
async def submit_feedback(data: ChatFeedback, current_user: dict = Depends(get_current_user)):
    """Submit feedback on a chatbot response"""
    db = get_database()
    
    try:
        result = await db.chat_messages.update_one(
            {"_id": ObjectId(data.message_id), "user_id": current_user["id"]},
            {"$set": {"feedback": data.feedback}}
        )
    except:
        raise HTTPException(status_code=400, detail="Invalid message ID")
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Message not found")
    
    return {"message": "Feedback submitted successfully"}


@router.post("/ticket")
async def create_ticket(data: SupportTicketCreate, current_user: dict = Depends(get_current_user)):
    """Create a support ticket for unresolved issues"""
    db = get_database()
    
    # Get recent chat history for context
    history = await get_chat_history(current_user["id"], limit=10)
    
    ticket_doc = {
        "user_id": current_user["id"],
        "user_name": current_user.get("name", "Customer"),
        "user_email": current_user.get("email", ""),
        "subject": data.subject,
        "description": data.description,
        "priority": data.priority,
        "status": "open",
        "assigned_agent": None,
        "chat_history": history[-5:] if history else [],
        "messages": [
            {
                "sender": "system",
                "message": f"Ticket created: {data.subject}",
                "timestamp": datetime.utcnow().isoformat()
            }
        ],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.support_tickets.insert_one(ticket_doc)
    
    return {
        "id": str(result.inserted_id),
        "message": "Support ticket created successfully. An agent will be assigned shortly.",
        "ticket_number": str(result.inserted_id)[-6:]
    }

@router.post("/tts")
async def generate_tts(data: TTSRequest, current_user: dict = Depends(get_current_user)):
    """Convert AI response text to speech using ElevenLabs"""
    if not settings.ELEVENLABS_API_KEY or settings.ELEVENLABS_API_KEY == "your-elevenlabs-api-key-here":
        raise HTTPException(status_code=500, detail="ElevenLabs API key not configured")
        
    voice_id = "EXAVITQu4vr4xnSDxMaL" # Professional, premium voice (Bella)
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": settings.ELEVENLABS_API_KEY
    }
    
    payload = {
        "text": data.text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75
        }
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=payload, headers=headers, timeout=30.0)
        
        if response.status_code != 200:
            print(f"ElevenLabs Error: {response.text}")
            raise HTTPException(status_code=response.status_code, detail="Voice generation failed")
            
        from fastapi.responses import Response
        return Response(content=response.content, media_type="audio/mpeg")
