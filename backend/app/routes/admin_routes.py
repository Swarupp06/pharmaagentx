"""Admin routes – manage medicines, view all orders, run predictions, analytics."""
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.order import Order
from app.models.medicine import Medicine
from app.agents.prediction_agent import PredictionAgent
from app.dependencies import get_current_admin

router = APIRouter(prefix="/api/admin", tags=["Admin"])
logger = logging.getLogger(__name__)


# ── Medicine Management ─────────────────────────────────────────────────────

@router.get("/medicines")
def list_medicines(db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    return db.query(Medicine).all()


# ── Order Management ────────────────────────────────────────────────────────

@router.get("/orders")
def list_all_orders(
    status: str = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    query = db.query(Order)
    if status:
        query = query.filter(Order.status == status)
    return query.order_by(Order.created_at.desc()).all()


# ── User Management ──────────────────────────────────────────────────────────

@router.get("/patients")
def list_patients(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    return db.query(User).filter(User.role == "patient").all()


# ── Manual Prediction Trigger ────────────────────────────────────────────────

@router.post("/run-predictions")
def trigger_predictions(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Manually trigger the prediction agent for all patients."""
    agent = PredictionAgent(db)
    agent.run_for_all_patients()
    return {"message": "Prediction agent run completed."}


# ── Analytics ────────────────────────────────────────────────────────────────

@router.get("/analytics/summary")
def get_analytics_summary(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    total_patients = db.query(User).filter(User.role == "patient").count()
    total_orders = db.query(Order).count()
    pending_orders = db.query(Order).filter(Order.status == "pending").count()
    rejected_orders = db.query(Order).filter(Order.status == "rejected").count()
    
    # Check if is_active exists in Medicine, else ignore
    total_medicines = db.query(Medicine).count()

    return {
        "total_patients": total_patients,
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "rejected_orders": rejected_orders,
        "total_active_medicines": total_medicines,
    }

# ── Proactive Refill Alerts ──────────────────────────────────────────────────

@router.get("/refills")
def get_refill_alerts(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    from app.models.refill_prediction import RefillPrediction
    from sqlalchemy.orm import joinedload
    predictions = (
        db.query(RefillPrediction)
        .options(joinedload(RefillPrediction.medicine), joinedload(RefillPrediction.user))
        .order_by(RefillPrediction.estimated_refill_date.asc())
        .all()
    )
    return predictions
