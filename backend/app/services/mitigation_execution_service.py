# backend/app/services/mitigation_execution_service.py

from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
import json

from ..core.database import SessionLocal
from ..models.fulfillment_log import FulfillmentLog
from ..models.mitigation_review import MitigationReview
from ..models.audit_log import AuditLog

from .mitigation_service import MitigationRecommendationService
from .explainability_service import get_medicine_risk_snapshot
from .warehouse_service import trigger_fulfillment
from .self_healing_service import calculate_instability_multiplier
from .system_governor_service import is_execution_allowed
from .confidence_engine import ConfidenceEngine

from backend.app.services.audit_service import create_audit_log


SAFE_AUTO_THRESHOLD = 80

RISK_WINDOW = 5
REVIEW_WINDOW = 10
MULTIPLIER_WINDOW = 6


# =====================================================
# STEP 45 — DRIFT DETECTION ENGINE (OBSERVATIONAL)
# =====================================================

def _detect_drift(db: Session, current_mode: str):

    findings = []

    recent_logs = (
        db.query(AuditLog)
        .order_by(desc(AuditLog.created_at))
        .limit(20)
        .all()
    )

    if not recent_logs:
        return False

    risk_logs = [log for log in recent_logs if log.risk_score is not None]

    # Risk Escalation Drift
    if len(risk_logs) >= RISK_WINDOW:
        last_risks = [log.risk_score for log in risk_logs[:RISK_WINDOW]]
        increasing_count = sum(
            1 for i in range(len(last_risks) - 1)
            if last_risks[i] < last_risks[i + 1]
        )
        if increasing_count >= 4:
            findings.append("RISK_ESCALATION_DRIFT")

    # Review Spike Drift
    review_logs = recent_logs[:REVIEW_WINDOW]
    review_count = sum(1 for log in review_logs if log.mode_at_time == "REVIEW")
    if review_count >= 6:
        findings.append("REVIEW_SPIKE_DRIFT")

    # Multiplier Oscillation Drift
    if len(risk_logs) >= MULTIPLIER_WINDOW:
        last_values = [log.risk_score for log in risk_logs[:MULTIPLIER_WINDOW]]
        flips = 0
        for i in range(1, len(last_values) - 1):
            prev = last_values[i - 1]
            curr = last_values[i]
            nxt = last_values[i + 1]
            if (prev < curr > nxt) or (prev > curr < nxt):
                flips += 1
        if flips >= 4:
            findings.append("MULTIPLIER_OSCILLATION_DRIFT")

    for drift in findings:
        db.add(
            AuditLog(
                event_type="DRIFT_DETECTED",
                actor="system",
                risk_score=None,
                mode_at_time=current_mode,
                decision=drift,
                reference_id=None,
                reference_table="system",
                created_at=datetime.utcnow()
            )
        )

    if findings:
        db.commit()

    return len(findings) > 0


# =====================================================
# MAIN ENTRY
# =====================================================

def execute_mitigation_if_safe(medicine_id: int):

    db: Session = SessionLocal()

    try:
        risk_snapshot = get_medicine_risk_snapshot(db, medicine_id)

        if not risk_snapshot or "error" in risk_snapshot:
            return risk_snapshot

        risk_score = risk_snapshot.get("risk_score", 0)

        allowed, reason = is_execution_allowed(
            db=db,
            risk_score=risk_score,
            safe_threshold=SAFE_AUTO_THRESHOLD
        )

        if not allowed:
            create_audit_log(
                db=db,
                event_type="SAFE_BLOCKED",
                actor="system",
                mode_at_time="SAFE",
                decision="blocked",
                risk_score=risk_score,
                reference_id=medicine_id,
                reference_table="medicines",
            )

            _log_execution(db, "BLOCKED_BY_GOVERNOR", reason)

            return {"status": "blocked", "reason": reason}

        mitigation_service = MitigationRecommendationService(db)
        mitigation = mitigation_service.get_mitigation_recommendation(medicine_id)
        action = mitigation.get("recommendation")

        base_quantity = risk_snapshot.get("recommended_restock_quantity", 0)
        adaptive_data = calculate_instability_multiplier(db, medicine_id)
        multiplier = adaptive_data.get("multiplier", 1.0)
        final_quantity = int(base_quantity * multiplier)

        current_mode = "AUTO"
        if reason == "REVIEW_MODE_ACTIVE":
            current_mode = "REVIEW"

        drift_detected = _detect_drift(db, current_mode)

        if current_mode == "REVIEW":

            review_id = _create_review_record(
                db, medicine_id, risk_score, action, final_quantity
            )

            create_audit_log(
                db=db,
                event_type="REVIEW_CREATED",
                actor="system",
                mode_at_time="REVIEW",
                decision="pending",
                risk_score=risk_score,
                reference_id=review_id,
                reference_table="mitigation_reviews",
            )

            _log_execution(db, "PENDING_REVIEW_CREATED",
                           f"Review ID: {review_id}")

            return {"status": "pending_review", "review_id": review_id}

        return _execute_action(
            db=db,
            medicine_id=medicine_id,
            action=action,
            final_quantity=final_quantity,
            risk_score=risk_score,
            multiplier=multiplier,
            current_mode=current_mode,
            drift_detected=drift_detected
        )

    finally:
        db.close()


# =====================================================
# ADMIN APPROVAL EXECUTION PATH (RESTORED)
# =====================================================

def execute_mitigation_from_payload(payload: dict):

    db: Session = SessionLocal()

    try:
        return _execute_action(
            db=db,
            medicine_id=payload["medicine_id"],
            action=payload["action"],
            final_quantity=payload["quantity"],
            risk_score=payload.get("risk_score", 0),
            multiplier=1.0,
            current_mode="REVIEW",
            drift_detected=False
        )
    finally:
        db.close()


# =====================================================
# EXECUTION ENGINE WITH CONFIDENCE
# =====================================================

def _execute_action(db: Session,
                    medicine_id: int,
                    action: str,
                    final_quantity: int,
                    risk_score: int,
                    multiplier: float,
                    current_mode: str,
                    drift_detected: bool):

    should_execute = False

    if action == "RESTOCK_IMMEDIATE":
        should_execute = risk_score >= SAFE_AUTO_THRESHOLD

    elif action == "SAFETY_STOCK_INCREASE":
        should_execute = True

    elif action in ["SUPPLIER_ESCALATION", "MONITOR"]:
        return {"status": "manual_required", "action": action}

    if not should_execute:
        return {"status": "blocked", "reason": "Execution condition not met"}

    trigger_fulfillment(medicine_id=medicine_id, quantity=final_quantity)

    confidence_data = ConfidenceEngine.calculate_confidence(
        risk_score=risk_score,
        drift_detected=drift_detected,
        multiplier=multiplier,
        system_mode=current_mode
    )

    create_audit_log(
        db=db,
        event_type="MITIGATION_EXECUTED",
        actor="system",
        mode_at_time=current_mode,
        decision="executed",
        risk_score=risk_score,
        reference_id=medicine_id,
        reference_table="medicines",
        metadata=confidence_data
    )

    _log_execution(
        db,
        status="AUTO_EXECUTED",
        message=f"{action} executed with qty {final_quantity}"
    )

    return {
        "status": "executed",
        "action": action,
        "quantity": final_quantity,
        "confidence": confidence_data
    }


# =====================================================
# REVIEW RECORD
# =====================================================

def _create_review_record(db: Session,
                          medicine_id: int,
                          risk_score: int,
                          action: str,
                          quantity: int):

    review = MitigationReview(
        mitigation_id=medicine_id,
        risk_score=risk_score,
        action_type=action,
        payload=json.dumps({
            "medicine_id": medicine_id,
            "action": action,
            "quantity": quantity,
            "risk_score": risk_score
        }),
        status="pending",
        created_at=datetime.utcnow()
    )

    db.add(review)
    db.commit()
    db.refresh(review)

    return review.id


# =====================================================
# FULFILLMENT LOG
# =====================================================

def _log_execution(db: Session, status: str, message: str):

    db.add(
        FulfillmentLog(
            order_id=None,
            status=status,
            message=message
        )
    )
    db.commit()