"""Predictive refill schedule model."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text
from app.database import Base


class RefillPrediction(Base):
    """Stores the AI-generated refill prediction for each patient-medicine pair."""
    __tablename__ = "refill_predictions"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    medicine_id = Column(Integer, ForeignKey("medicines.id"), nullable=False, index=True)
    medicine_name = Column(String(255), nullable=False)

    # Prediction data
    average_daily_dose = Column(Float, default=1.0)
    days_supply_remaining = Column(Float, nullable=True)
    predicted_runout_date = Column(DateTime, nullable=True)
    next_refill_suggested_date = Column(DateTime, nullable=True)

    # Historical analysis
    total_orders = Column(Integer, default=0)
    avg_interval_days = Column(Float, nullable=True)
    adherence_score = Column(Float, default=100.0)  # 0-100%

    # Notification state
    reminder_sent = Column(Boolean, default=False)
    reminder_sent_at = Column(DateTime, nullable=True)
    auto_refill_enabled = Column(Boolean, default=False)

    # AI confidence
    confidence_score = Column(Float, default=0.0)
    langfuse_trace_id = Column(String(128), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return (
            f"<RefillPrediction patient={self.patient_id} "
            f"medicine={self.medicine_name} runout={self.predicted_runout_date}>"
        )
