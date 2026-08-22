"""
TABLE: warehouse_logs
=====================
WHY: Full audit log of every webhook call to the warehouse mock API.
     Stores the raw JSON payload so failed dispatches can be replayed.
     status tracks the warehouse response lifecycle.

HACKATHON: Real-world backend action ✅, Langfuse-correlated tracing.

DESIGN: webhook_payload stored as JSON text — avoids rigid schema while
        retaining full auditability. order_id is nullable to allow
        stock-reorder webhooks that are not tied to one order.

INDEX:
  - order_id → "what warehouse events belong to order #42?"
  - status   → admin dashboard: "show failed webhooks"
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text,
    DateTime, ForeignKey, Index
)
from sqlalchemy.orm import relationship
from app.database import Base


class WarehouseLog(Base):
    __tablename__ = "warehouse_logs"

    id              = Column(Integer, primary_key=True, index=True)
    order_id        = Column(Integer, ForeignKey("orders.id", ondelete="SET NULL"),
                             nullable=True, index=True)
                    # nullable — stock reorders not linked to a patient order
    webhook_payload = Column(Text, nullable=False)
                    # full JSON body sent/received, stored as string
    status          = Column(String(30), default="dispatched")
                    # dispatched | confirmed | failed | replayed
    response_body   = Column(Text, nullable=True)
                    # warehouse API response for debugging
    timestamp       = Column(DateTime, default=datetime.utcnow, nullable=False)

    # ── Relationships ───────────────────────────────────────────────────────
    order = relationship("Order", back_populates="warehouse_log")

    __table_args__ = (
        Index("ix_warehouse_order",  "order_id"),
        Index("ix_warehouse_status", "status"),
    )

    def __repr__(self):
        return f"<WarehouseLog order={self.order_id} status={self.status}>"
