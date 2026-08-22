"""
TABLE: medicines
================
WHY: Master formulary loaded from Excel medicine sheet.
     product_id_original preserves the Excel "product id" for traceability.
     pzn is the German Pharmazentralnummer — unique product identifier.
     stock + prescription_required are NOT in Excel → added by system.

HACKATHON: Inventory management, safety enforcement, predictive refills.

INDEXES:
  - name (partial lower)   → conversational search: "I need paracetamol"
  - pzn                    → exact lookup by pharmacist
  - prescription_required  → policy agent filter
  - stock                  → low-stock admin alert queries
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean,
    DateTime, Text, Index
)
from sqlalchemy.orm import relationship
from app.database import Base


class Medicine(Base):
    __tablename__ = "medicines"

    id                  = Column(Integer, primary_key=True, index=True)
    product_id_original = Column(String(50), nullable=True, index=True)
                         # "product id" from Excel — kept for audit trail
    name                = Column(String(255), nullable=False, index=True)
    pzn                 = Column(String(20), nullable=True, unique=True, index=True)
                         # Pharmazentralnummer — German unique drug code
    price               = Column(Float, nullable=False, default=0.0)
                         # from "price rec" column in Excel
    package_size        = Column(String(80), nullable=True)
                         # e.g. "30 tablets", "100ml"
    description         = Column(Text, nullable=True)
                         # from "descriptions" column

    # ── System-added fields (not in Excel) ──────────────────────────────────
    stock               = Column(Integer, default=100, nullable=False)
                         # randomly seeded 50–200 on first import
    prescription_required = Column(Boolean, default=False, nullable=False)
                         # set True if seen in order history Prescription Required column
    is_active           = Column(Boolean, default=True)
    created_at          = Column(DateTime, default=datetime.utcnow)

    # ── Relationships ───────────────────────────────────────────────────────
    order_items         = relationship("OrderItem", back_populates="medicine")
    refill_predictions  = relationship("RefillPrediction", back_populates="medicine")

    # ── Indexes ─────────────────────────────────────────────────────────────
    __table_args__ = (
        Index("ix_medicines_name_lower", "name"),         # fast conversational search
        Index("ix_medicines_rx_stock", "prescription_required", "stock"),
    )

    def __repr__(self):
        return f"<Medicine pzn={self.pzn} name={self.name!r} stock={self.stock}>"
