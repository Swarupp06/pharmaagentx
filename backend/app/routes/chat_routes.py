"""
Pharma Agent - Chat Routes
The primary conversational API entry point connecting the user to the Orchestrator.
"""
import uuid
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.chat_log import ChatLog
from app.schemas.chat_schema import ChatMessageRequest, ChatMessageResponse, ChatHistoryResponse, ChatLogSchema
from app.agents.orchestrator import Orchestrator
from app.dependencies import get_current_user

router = APIRouter(prefix="/api/chat", tags=["Chat"])
logger = logging.getLogger(__name__)


@router.post("", response_model=ChatMessageResponse)
def handle_chat(
    payload: ChatMessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Submit a user message to the agentic pipeline.
    Requires authentication via get_current_user.
    """
    message_text = payload.message.strip()
    if not message_text:
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    session_id = str(uuid.uuid4())
    
    # 1. Store User Message
    user_msg = ChatLog(
        user_id=current_user.id,
        session_id=session_id,
        role="user",
        message=message_text,
    )
    db.add(user_msg)
    db.commit()

    # 2. Run Orchestrator Pipeline
    orchestrator = Orchestrator(db)
    context = orchestrator.process_message(
        user_id=current_user.id,
        session_id=session_id,
        raw_message=message_text
    )

    # 3. Determine overall status mapping
    status_label = "info"
    if context.intent in ["order", "refill"]:
        if context.inventory_approved and context.policy_approved:
            status_label = "approved"
        else:
            status_label = "rejected"

    # 4. Store Agent Reply
    trace_id = context.trace_context.trace_id if getattr(context, 'trace_context', None) else None
    trace_url = context.trace_context.trace_url if getattr(context, 'trace_context', None) else None
    
    agent_msg = ChatLog(
        user_id=current_user.id,
        session_id=session_id,
        role="assistant",
        message=context.final_reply,
        agent_name="Orchestrator",
        intent=context.intent,
    )
    db.add(agent_msg)
    db.commit()

    # 5. Return Clean JSON structure
    return {
        "status": status_label,
        "message": context.final_reply,
        "order_id": context.order_id,
        "trace_id": trace_id,
        "trace_url": trace_url
    }


@router.get("/history", response_model=ChatHistoryResponse)
def get_chat_history(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Retrieve message history for the authenticated user.
    """
    messages = (
        db.query(ChatLog)
        .filter(ChatLog.user_id == current_user.id)
        .order_by(ChatLog.timestamp.desc())
        .limit(limit)
        .all()
    )
    
    # Reverse to chronological order
    messages = list(reversed(messages))
    return {"messages": messages}
