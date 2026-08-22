"""Medical information model – patient allergies, conditions, medications history."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON
from app.database import Base


class MedicalInfo(Base):
    """Stores patient medical profile used by the Policy Agent for safety checks."""
    __tablename__ = "medical_info"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False, index=True)

    # Allergies – stored as JSON list of strings
    known_allergies = Column(JSON, default=list)
    allergy_doc_verified = Column(Boolean, default=False)

    # Chronic conditions
    chronic_conditions = Column(JSON, default=list)  # e.g. ["diabetes", "hypertension"]

    # Current medications (ongoing prescriptions)
    current_medications = Column(JSON, default=list)  # e.g. ["metformin", "lisinopril"]

    # Doctor / primary care info
    primary_doctor_name = Column(String(150), nullable=True)
    primary_doctor_contact = Column(String(80), nullable=True)

    # Emergency contact
    emergency_contact_name = Column(String(150), nullable=True)
    emergency_contact_phone = Column(String(30), nullable=True)

    # Additional notes (filled by admin / pharmacist)
    clinical_notes = Column(Text, nullable=True)

    # AI-computed health score (0-100)
    health_score = Column(Integer, default=100)
    health_score_updated_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<MedicalInfo patient_id={self.patient_id}>"
