from datetime import datetime, timedelta
from sqlalchemy import desc

from ..core.integrity_score_engine import DeterministicIntegrityScoreEngine
from ..core.database import SessionLocal
from ..models.audit_log import AuditLog

from ..services.drift_detection_service import detect_drift


class IntegrityService:

    @staticmethod
    def _calculate_drift_score(drift_findings: list) -> float:
        count = len(drift_findings)

        if count == 0:
            return 0.0
        elif count == 1:
            return 0.2
        elif count == 2:
            return 0.35
        else:
            return 0.5

    @staticmethod
    def _calculate_instability_index(db):
        logs = (
            db.query(AuditLog)
            .order_by(desc(AuditLog.created_at))  # ✅ FIXED
            .limit(15)
            .all()
        )

        if len(logs) < 2:
            return 0

        changes = 0
        for i in range(len(logs) - 1):
            if logs[i].mode_at_time != logs[i + 1].mode_at_time:
                changes += 1

        return changes

    @staticmethod
    def _calculate_high_severity_count(db):
        cutoff = datetime.utcnow() - timedelta(hours=24)

        logs = (
            db.query(AuditLog)
            .filter(AuditLog.created_at >= cutoff)  # ✅ FIXED
            .all()
        )

        high = [log for log in logs if log.risk_score and log.risk_score >= 80]

        return len(high)

    @staticmethod
    def _get_current_governance_state(db):
        latest_log = (
            db.query(AuditLog)
            .order_by(desc(AuditLog.created_at))  # ✅ FIXED
            .first()
        )

        if not latest_log:
            return "SAFE"

        return latest_log.mode_at_time or "SAFE"

    @staticmethod
    def compute_integrity():

        db = SessionLocal()

        # 1️⃣ Drift
        drift_findings = detect_drift(db)
        drift_score = IntegrityService._calculate_drift_score(drift_findings)

        # 2️⃣ Instability
        instability_index = IntegrityService._calculate_instability_index(db)

        # 3️⃣ High Severity
        high_severity_count = IntegrityService._calculate_high_severity_count(db)

        # 4️⃣ Governance
        governance_state = IntegrityService._get_current_governance_state(db)

        engine = DeterministicIntegrityScoreEngine(
            drift_score=drift_score,
            instability_index=instability_index,
            high_severity_count=high_severity_count,
            governance_state=governance_state
        )

        result = engine.compute()

        db.close()

        return result