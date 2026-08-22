"""
TABLE: medicines
================
WHY: Master formulary loaded from Excel medicine sheet.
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
    name                = Column(String(255), nullable=False, unique=True, index=True)
    generic_name        = Column(String(255), nullable=True)
    brand               = Column(String(255), nullable=True)
    category            = Column(String(255), nullable=True)
    
    prescription_required = Column(Boolean, default=False, nullable=False)
    
    dosage_form         = Column(String(80), nullable=True)
    strength            = Column(String(80), nullable=True)
    unit                = Column(String(80), nullable=True)
    
    price               = Column(Float, nullable=False, default=0.0)
    stock               = Column(Integer, default=0, nullable=False)
    
    reorder_level       = Column(Integer, nullable=True)
    max_stock           = Column(Integer, nullable=True)
    controlled_substance= Column(Boolean, default=False)
    
    common_allergies    = Column(Text, nullable=True)
    description         = Column(Text, nullable=True)

    is_active           = Column(Boolean, default=True)
    created_at          = Column(DateTime, default=datetime.utcnow)

    # Relationships
    order_items         = relationship("OrderItem", back_populates="medicine")
    refill_predictions  = relationship("RefillPrediction", back_populates="medicine")

    __table_args__ = (
        Index("ix_medicines_name_lower", "name"),
        Index("ix_medicines_rx_stock", "prescription_required", "stock"),
    )

    def __repr__(self):
        return f"<Medicine name={self.name!r} stock={self.stock}>"
