"""Upload routes – prescription images and allergy documents."""
import os
import logging
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.medical_record import MedicalRecord
from app.config import settings
from app.dependencies import get_current_patient

router = APIRouter(prefix="/api/upload", tags=["File Uploads"])
logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf", ".webp"}
MAX_SIZE_BYTES = settings.MAX_FILE_SIZE_MB * 1024 * 1024


def _validate_and_save(file: UploadFile, dest_dir: str, prefix: str) -> str:
    """Validate file type/size and save to dest_dir. Returns saved path."""
    ext = os.path.splitext(file.filename or "")[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"File type '{ext}' not allowed. Use: {ALLOWED_EXTENSIONS}")

    os.makedirs(dest_dir, exist_ok=True)
    from datetime import datetime
    unique_name = f"{prefix}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{ext}"
    save_path = os.path.join(dest_dir, unique_name)

    content = file.file.read()
    if len(content) > MAX_SIZE_BYTES:
        raise HTTPException(status_code=413, detail=f"File too large. Max size: {settings.MAX_FILE_SIZE_MB} MB.")

    with open(save_path, "wb") as f:
        f.write(content)
    return save_path


@router.post("/prescription/{order_id}")
def upload_prescription(
    order_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_patient),
):
    """Upload a prescription image for an existing order."""
    from app.models.order import Order
    order = db.query(Order).filter(Order.id == order_id, Order.user_id == current_user.id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")

    dest_dir = os.path.join(settings.UPLOAD_DIR, "prescriptions")
    saved_path = _validate_and_save(file, dest_dir, prefix=f"rx_{current_user.id}_{order_id}")

    order.prescription_verified = True # Simulated OCR/Approval placeholder
    db.commit()
    
    # Also attach to MedicalRecord
    record = db.query(MedicalRecord).filter(MedicalRecord.user_id == current_user.id).first()
    if not record:
        record = MedicalRecord(user_id=current_user.id)
        db.add(record)
    record.prescription_image_path = saved_path
    db.commit()

    logger.info(f"Prescription uploaded for order #{order_id}: {saved_path}")
    return {"message": "Prescription uploaded successfully.", "path": saved_path}


@router.post("/allergy-doc")
def upload_allergy_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_patient),
):
    """Upload an allergy document (medical report / letter)."""
    dest_dir = os.path.join(settings.UPLOAD_DIR, "allergies")
    saved_path = _validate_and_save(file, dest_dir, prefix=f"allergy_{current_user.id}")

    record = db.query(MedicalRecord).filter(MedicalRecord.user_id == current_user.id).first()
    if not record:
        record = MedicalRecord(user_id=current_user.id)
        db.add(record)
        
    record.allergy_image_path = saved_path
    db.commit()
    logger.info(f"Allergy doc uploaded for patient #{current_user.id}: {saved_path}")
    return {"message": "Allergy document uploaded successfully.", "path": saved_path}
