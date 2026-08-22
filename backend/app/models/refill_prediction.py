"""
TABLE: refill_predictions
=========================
WHY: Stores AI-computed refill dates per patient-medicine pair.
     Derived from order_items.dosage_frequency + quantity + purchase date.
     alert_generated prevents duplicate reminder spamming.

HACKATHON: Predictive refill intelligence ✅ (core differentiator).

FORMULA PREVIEW (full logic in refill_calculator.py):
  Once daily  + qty 30 → refill in 30 days
  Twice daily + qty 30 → refill in 15 days
  Weekly      + qty 4  → refill in 28 days

INDEXES:
  - user_id + estimated_refill_date → "who needs refills this week?"
  - alert_generated = False         → scheduler daily scan
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, Float, Boolean,
    DateTime, ForeignKey, Index
)
from sqlalchemy.orm import relationship
from app.database import Base


class RefillPrediction(Base):
    __tablename__ = "refill_predictions"

    id                   = Column(Integer, primary_key=True, index=True)
    user_id              = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"),
                                  nullable=False, index=True)
    medicine_id          = Column(Integer, ForeignKey("medicines.id", ondelete="CASCADE"),
                                  nullable=False, index=True)
    last_purchase_date   = Column(DateTime, nullable=False)
    estimated_refill_date = Column(DateTime, nullable=False)
    days_supply          = Column(Float, default=0.0)
                          # computed days: qty / daily_dose_units
    confidence_score     = Column(Float, default=1.0)
                          # 0–1: higher when patient has many orders to average
    alert_generated      = Column(Boolean, default=False, nullable=False)
                          # True once email/WhatsApp reminder fired
    created_at           = Column(DateTime, default=datetime.utcnow)
    updated_at           = Column(DateTime, default=datetime.utcnow,
                                  onupdate=datetime.utcnow)

    # ── Relationships ───────────────────────────────────────────────────────
    user     = relationship("User",     back_populates="refill_predictions")
    medicine = relationship("Medicine", back_populates="refill_predictions")

    __table_args__ = (
        Index("ix_refill_user_date",  "user_id", "estimated_refill_date"),
        Index("ix_refill_alert_due",  "alert_generated", "estimated_refill_date"),
    )

    def __repr__(self):
        return (
            f"<RefillPrediction user={self.user_id} med={self.medicine_id} "
            f"due={self.estimated_refill_date}>"
        )
