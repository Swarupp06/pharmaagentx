"""
TABLE: order_items
==================
WHY: Junction between orders and medicines (one-to-many).
     Normalisation: each medicine line is a separate row.
     price_at_time denormalizes the price to preserve historical pricing
     even if the medicine price changes later.
     dosage_frequency comes from Excel order history sheet.

HACKATHON: Refill prediction (uses dosage_frequency + quantity).

INDEXES:
  - order_id   → fetch all items for one order (most common join)
  - medicine_id → "what orders contain this drug?" (admin analytics)
"""
from sqlalchemy import (
    Column, Integer, String, Float, ForeignKey, Index
)
from sqlalchemy.orm import relationship
from app.database import Base


class OrderItem(Base):
    __tablename__ = "order_items"

    id               = Column(Integer, primary_key=True, index=True)
    order_id         = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"),
                              nullable=False, index=True)
    medicine_id      = Column(Integer, ForeignKey("medicines.id", ondelete="RESTRICT"),
                              nullable=False, index=True)
    quantity         = Column(Integer, nullable=False, default=1)
    dosage_frequency = Column(String(50), nullable=True)
                      # "Once daily" | "Twice daily" | "Weekly" | "Monthly" | "As needed"
                      # directly from Excel "Dosage Frequency" column
    price_at_time    = Column(Float, nullable=False, default=0.0)
                      # snapshot of medicine.price at order time — immutable history

    # ── Relationships ───────────────────────────────────────────────────────
    order    = relationship("Order",    back_populates="items")
    medicine = relationship("Medicine", back_populates="order_items")

    __table_args__ = (
        Index("ix_order_items_order",    "order_id"),
        Index("ix_order_items_medicine", "medicine_id"),
    )

    def __repr__(self):
        return (
            f"<OrderItem order={self.order_id} med={self.medicine_id} "
            f"qty={self.quantity} freq={self.dosage_frequency!r}>"
        )
