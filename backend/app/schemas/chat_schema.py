"""
Pydantic schemas for the true multi-agent Chat API.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class ChatMessageRequest(BaseModel):
    message: str


class ChatMessageResponse(BaseModel):
    status: str
    message: str
    order_id: Optional[int] = None
    trace_id: Optional[str] = None
    trace_url: Optional[str] = None


class ChatLogSchema(BaseModel):
    id: int
    user_id: int
    session_id: str
    role: str
    message: str
    agent_name: Optional[str]
    intent: Optional[str]
    timestamp: datetime

    class Config:
        from_attributes = True


class ChatHistoryResponse(BaseModel):
    messages: List[ChatLogSchema]
