from backend.app.services.refill_predictor import predict_refills
from backend.app.core.database import SessionLocal


def run_refill_check(patient_id: int):
    """
    Runs refill prediction logic safely using DB session.
    """

    db = SessionLocal()

    try:
        predictions = predict_refills(db, patient_id)

        if not predictions:
            return False, {"message": "No refill history found."}

        # Check if any medicine is overdue or nearly due
        for item in predictions:
            if item["overdue"] or item["days_remaining"] <= 2:
                return True, item

        return False, {"message": "No urgent refill needed."}

    finally:
        db.close()