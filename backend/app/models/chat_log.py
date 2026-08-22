"""
TABLE: chat_logs
================
WHY: Full audit trail of every AI conversation message.
     role distinguishes user input, AI replies, and internal agent decisions.
     agent_name records WHICH agent produced this message (for Langfuse cross-ref).
     Medical-critical: regulators require chat records for prescription decisions.

HACKATHON: Conversational ordering ✅, Multi-agent observability ✅.

INDEXES:
  - user_id + timestamp → patient's conversation history (newest first)
  - agent_name          → debugging: "show me all Policy Agent decisions"
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.database import Base


class ChatLog(Base):
    __tablename__ = "chat_logs"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"),
                        nullable=False, index=True)
    message    = Column(Text, nullable=False)
    role       = Column(String(20), nullable=False)
               # "user" | "assistant" | "agent"
    agent_name = Column(String(80), nullable=True)
               # e.g. "ConversationAgent" | "PolicyAgent" | "Orchestrator"
    session_id = Column(String(64), nullable=True, index=True)
               # groups messages into one conversation turn
    intent     = Column(String(50), nullable=True)
               # e.g. "order" | "refill" | "info"
    timestamp  = Column(DateTime, default=datetime.utcnow, nullable=False)

    # ── Relationships ───────────────────────────────────────────────────────
    user = relationship("User", back_populates="chat_logs")

    __table_args__ = (
        Index("ix_chat_logs_user_ts",    "user_id", "timestamp"),
        Index("ix_chat_logs_agent",      "agent_name"),
        Index("ix_chat_logs_session",    "session_id"),
    )

    def __repr__(self):
        return f"<ChatLog user={self.user_id} role={self.role} agent={self.agent_name}>"
