from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ChatMessageCreate(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)


class ChatFeedback(BaseModel):
    message_id: str
    feedback: str = Field(..., pattern="^(positive|negative)$")


class TicketPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TicketStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class SupportTicketCreate(BaseModel):
    subject: str = Field(..., min_length=2, max_length=200)
    description: str = ""
    priority: TicketPriority = TicketPriority.MEDIUM


class SupportTicketUpdate(BaseModel):
    status: Optional[TicketStatus] = None
    assigned_agent: Optional[str] = None
    priority: Optional[TicketPriority] = None
