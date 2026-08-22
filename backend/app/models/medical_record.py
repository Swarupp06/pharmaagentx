"""
TABLE: medical_records
======================
WHY: One-to-one with users. Stores allergy text + image paths for
     both allergy documents and prescription scans.
     Policy Agent reads allergy_text before approving any order.

HACKATHON: Prescription image validation ✅, Allergy image upload ✅,
           Safety & policy enforcement ✅.

DESIGN: allergy_image_path / prescription_image_path store the
        filesystem path (relative to UPLOAD_DIR). The file itself
        is stored on disk; only the path lives in SQLite for portability.

INDEX:
  - user_id → instant lookup during policy check (O(1) FK lookup)
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class MedicalRecord(Base):
    __tablename__ = "medical_records"

    id                    = Column(Integer, primary_key=True, index=True)
    user_id               = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"),
                                   unique=True, nullable=False, index=True)
                           # unique=True enforces one record per patient
    allergy_text          = Column(Text, nullable=True)
                           # free-text: "penicillin, aspirin, latex"
    allergy_image_path    = Column(String(512), nullable=True)
                           # e.g. "uploads/allergies/allergy_PAT001_20260301.jpg"
    prescription_image_path = Column(String(512), nullable=True)
                           # e.g. "uploads/prescriptions/rx_PAT001_ord42.jpg"
    chronic_conditions    = Column(Text, nullable=True)
                           # JSON array: ["diabetes","hypertension"]
    current_medications   = Column(Text, nullable=True)
                           # JSON array for drug-interaction checks
    last_updated          = Column(DateTime, default=datetime.utcnow,
                                   onupdate=datetime.utcnow)

    # ── Relationships ───────────────────────────────────────────────────────
    user = relationship("User", back_populates="medical_record")

    def __repr__(self):
        return f"<MedicalRecord user_id={self.user_id}>"
