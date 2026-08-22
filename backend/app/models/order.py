"""
TABLE: orders
=============
WHY: One order per patient visit / chat-session checkout.
     Keeps status lifecycle (pending → approved → rejected → fulfilled).
     prescription_verified ties back to uploaded image in medical_records.
     total_amount is denormalized for fast dashboard aggregation.

HACKATHON: Real-world backend action, Admin panel approval flow.

INDEXES:
  - user_id + order_date → patient history query (newest first)
  - status               → admin queue (pending orders first)
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean,
    DateTime, Text, ForeignKey, Index
)
from sqlalchemy.orm import relationship
from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id                    = Column(Integer, primary_key=True, index=True)
    user_id               = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"),
                                   nullable=False, index=True)
    order_date            = Column(DateTime, default=datetime.utcnow, nullable=False)
    status                = Column(String(20), default="pending", nullable=False)
                           # pending | approved | rejected | fulfilled
    total_amount          = Column(Float, default=0.0)
                           # sum of (qty × price_at_time) across items — denormalized
    prescription_verified = Column(Boolean, default=False)
    rejection_reason      = Column(Text, nullable=True)
    created_at            = Column(DateTime, default=datetime.utcnow)

    # ── Relationships ───────────────────────────────────────────────────────
    user          = relationship("User", back_populates="orders")
    items         = relationship("OrderItem", back_populates="order",
                                 cascade="all, delete-orphan")
    warehouse_log = relationship("WarehouseLog", back_populates="order",
                                 uselist=False)

    # ── Indexes ─────────────────────────────────────────────────────────────
    __table_args__ = (
        Index("ix_orders_user_date", "user_id", "order_date"),
        Index("ix_orders_status",    "status"),
    )

    def __repr__(self):
        return f"<Order id={self.id} user={self.user_id} status={self.status}>"
