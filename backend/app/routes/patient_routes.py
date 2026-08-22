"""Patient routes – profile, orders, medical info, refill predictions."""
import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.order import Order
from app.models.refill_prediction import RefillPrediction
from app.models.medical_record import MedicalRecord
from app.dependencies import get_current_patient

router = APIRouter(prefix="/api/patient", tags=["Patient"])
logger = logging.getLogger(__name__)


@router.get("/profile")
def get_patient_profile(current_user: User = Depends(get_current_patient)):
    return current_user


@router.get("/orders")
def get_my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_patient),
):
    orders = db.query(Order).filter(Order.user_id == current_user.id).order_by(Order.created_at.desc()).all()
    return orders


@router.get("/orders/{order_id}")
def get_order_detail(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_patient),
):
    order = db.query(Order).filter(Order.id == order_id, Order.user_id == current_user.id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    return order


@router.get("/medical-record")
def get_medical_record(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_patient),
):
    record = db.query(MedicalRecord).filter(MedicalRecord.user_id == current_user.id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Medical record not found.")
    return record


@router.get("/refill-predictions")
def get_refill_predictions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_patient),
):
    from sqlalchemy.orm import joinedload
    predictions = (
        db.query(RefillPrediction)
        .options(joinedload(RefillPrediction.medicine))
        .filter(RefillPrediction.user_id == current_user.id)
        .order_by(RefillPrediction.estimated_refill_date.asc())
        .all()
    )
    return predictions
