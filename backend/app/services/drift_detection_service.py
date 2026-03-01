from sqlalchemy.orm import Session
from sqlalchemy import desc
from ..models.audit_log import AuditLog
from datetime import datetime

# Deterministic thresholds
RISK_WINDOW = 5
REVIEW_WINDOW = 10
MULTIPLIER_WINDOW = 6


def detect_drift(db: Session):

    findings = []

    # Fetch recent mitigation-related audit logs
    recent_logs = (
        db.query(AuditLog)
        .order_by(desc(AuditLog.created_at))  # ✅ FIXED
        .limit(20)
        .all()
    )

    if not recent_logs:
        return findings

    # -------------------------
    # 1️⃣ Risk Escalation Drift
    # -------------------------
    risk_logs = [log for log in recent_logs if log.risk_score is not None]

    if len(risk_logs) >= RISK_WINDOW:
        last_risks = [log.risk_score for log in risk_logs[:RISK_WINDOW]]
        increasing_count = sum(
            1 for i in range(len(last_risks) - 1)
            if last_risks[i] < last_risks[i + 1]
        )

        if increasing_count >= 4:
            findings.append("RISK_ESCALATION_DRIFT")

    # -------------------------
    # 2️⃣ Review Spike Drift
    # -------------------------
    review_logs = recent_logs[:REVIEW_WINDOW]
    review_count = sum(1 for log in review_logs if log.mode_at_time == "REVIEW")

    if review_count >= 6:
        findings.append("REVIEW_SPIKE_DRIFT")

    # -------------------------
    # 3️⃣ Multiplier Oscillation
    # -------------------------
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

    return findings