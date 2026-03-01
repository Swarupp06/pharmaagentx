from typing import Dict, List


class DeterministicAnomalyAttribution:
    """
    Step 48 — Deterministic Anomaly Attribution Layer

    Read-only deterministic explanation layer.
    Does NOT affect mitigation, governor, or advisory logic.
    """

    RISK_WEIGHT = 0.30
    INSTABILITY_WEIGHT = 0.25
    DRIFT_WEIGHT = 0.25
    FORECAST_WEIGHT = 0.20

    SAFE_THRESHOLD = 0.70

    @classmethod
    def generate(
        cls,
        risk_snapshot: Dict,
        instability_metrics: Dict,
        confidence_score: float
    ) -> Dict:

        contributors: List[Dict] = []

        # Risk Pressure
        risk_index = risk_snapshot.get("risk_index", 0)
        if risk_index > cls.SAFE_THRESHOLD:
            degradation = (risk_index - cls.SAFE_THRESHOLD) * cls.RISK_WEIGHT
            contributors.append({
                "factor": "risk_pressure",
                "metric_value": round(risk_index, 4),
                "threshold": cls.SAFE_THRESHOLD,
                "degradation_weight": round(degradation, 4),
                "status": "elevated"
            })

        # Inventory Instability
        variance_index = instability_metrics.get("variance_index", 0)
        if variance_index > cls.SAFE_THRESHOLD:
            degradation = (variance_index - cls.SAFE_THRESHOLD) * cls.INSTABILITY_WEIGHT
            contributors.append({
                "factor": "inventory_instability",
                "metric_value": round(variance_index, 4),
                "threshold": cls.SAFE_THRESHOLD,
                "degradation_weight": round(degradation, 4),
                "status": "elevated"
            })

        # Drift Deviation
        drift_score = instability_metrics.get("drift_score", 0)
        if drift_score > cls.SAFE_THRESHOLD:
            degradation = (drift_score - cls.SAFE_THRESHOLD) * cls.DRIFT_WEIGHT
            contributors.append({
                "factor": "drift_deviation",
                "metric_value": round(drift_score, 4),
                "threshold": cls.SAFE_THRESHOLD,
                "degradation_weight": round(degradation, 4),
                "status": "elevated"
            })

        # Demand Volatility
        forecast_error = instability_metrics.get("forecast_error", 0)
        if forecast_error > cls.SAFE_THRESHOLD:
            degradation = (forecast_error - cls.SAFE_THRESHOLD) * cls.FORECAST_WEIGHT
            contributors.append({
                "factor": "demand_volatility",
                "metric_value": round(forecast_error, 4),
                "threshold": cls.SAFE_THRESHOLD,
                "degradation_weight": round(degradation, 4),
                "status": "elevated"
            })

        total_degradation = round(
            sum(item["degradation_weight"] for item in contributors),
            4
        )

        return {
            "confidence_score": round(confidence_score, 4),
            "total_degradation_explained": total_degradation,
            "contributing_factors": contributors,
            "deterministic": True,
            "explainable": True,
            "audit_ready": True
        }