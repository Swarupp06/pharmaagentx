"""Stock initializer – seeds the DB with default medicines if empty."""
import logging
from sqlalchemy.orm import Session
from app.models.medicine import Medicine

logger = logging.getLogger(__name__)

DEFAULT_MEDICINES = [
    {"name": "Paracetamol", "price": 2.50, "stock": 300, "prescription_required": False, "description": "Pain reliever and fever reducer"},
    {"name": "Amoxicillin", "price": 8.00, "stock": 150, "prescription_required": True, "description": "Penicillin antibiotic"},
    {"name": "Metformin", "price": 5.50, "stock": 200, "prescription_required": True, "description": "Oral diabetes medicine"},
    {"name": "Lisinopril", "price": 6.00, "stock": 180, "prescription_required": True, "description": "ACE inhibitor for blood pressure"},
    {"name": "Cetirizine", "price": 3.00, "stock": 250, "prescription_required": False, "description": "Antihistamine for allergies"},
    {"name": "Omeprazole", "price": 7.00, "stock": 200, "prescription_required": False, "description": "Proton pump inhibitor for acid reflux"},
    {"name": "Aspirin", "price": 1.50, "stock": 400, "prescription_required": False, "description": "NSAID pain reliever and blood thinner"},
    {"name": "Atorvastatin", "price": 12.00, "stock": 120, "prescription_required": True, "description": "Statin for lowering cholesterol"},
    {"name": "Azithromycin", "price": 15.00, "stock": 100, "prescription_required": True, "description": "Macrolide antibiotic"},
    {"name": "Ibuprofen", "price": 4.00, "stock": 300, "prescription_required": False, "description": "Nonsteroidal anti-inflammatory drug"},
]


def initialize_stock(db: Session):
    """Seed default medicines if the medicine table is empty."""
    count = db.query(Medicine).count()
    if count > 0:
        logger.info(f"Stock already initialized ({count} medicines). Skipping seed.")
        return

    for data in DEFAULT_MEDICINES:
        med = Medicine(**data)
        db.add(med)
    db.commit()
    logger.info(f"✅ Stock initialized with {len(DEFAULT_MEDICINES)} default medicines.")
