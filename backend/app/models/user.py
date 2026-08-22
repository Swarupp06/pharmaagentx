"""
TABLE: users
============
WHY: Central identity store for patients + admins.
     patient_code maps legacy Excel Patient ID (PAT001).
     health_score is computed by our AI health scorer.
     auto_refill_enabled drives the Prediction Agent.

HACKATHON: Admin + Patient panel, Predictive intelligence, Safety.

INDEXES:
  - email        → fast login lookup (OAuth2 flow)
  - patient_code → fast Excel import matching
  - role         → admin dashboard listing
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Boolean, Float,
    DateTime, Index
)
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id                  = Column(Integer, primary_key=True, index=True)
    patient_code        = Column(String(20), unique=True, nullable=True, index=True)
                         # e.g. "PAT001" — from Excel Patient ID column
    name                = Column(String(120), nullable=False)
    age                 = Column(Integer, nullable=True)
    gender              = Column(String(10), nullable=True)       # Male/Female/Other
    email               = Column(String(255), unique=True, index=True, nullable=False)
    phone               = Column(String(30), nullable=True)
    password_hash       = Column(String(255), nullable=False)
    role                = Column(String(10), default="patient")   # patient | admin
    health_score        = Column(Integer, default=100)            # 0–100 AI-computed
    auto_refill_enabled = Column(Boolean, default=False)
    is_active           = Column(Boolean, default=True)
    created_at          = Column(DateTime, default=datetime.utcnow)

    # ── Relationships ───────────────────────────────────────────────────────
    orders              = relationship("Order", back_populates="user", lazy="dynamic")
    medical_record      = relationship("MedicalRecord", back_populates="user", uselist=False)
    chat_logs           = relationship("ChatLog", back_populates="user", lazy="dynamic")
    refill_predictions  = relationship("RefillPrediction", back_populates="user", lazy="dynamic")

    # ── Composite index: role + is_active → fast admin dashboard list ───────
    __table_args__ = (
        Index("ix_users_role_active", "role", "is_active"),
    )

    def __repr__(self):
        return f"<User {self.patient_code or self.email} role={self.role}>"
