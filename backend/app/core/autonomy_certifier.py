class EnterpriseAutonomyCertifier:
    """
    Deterministic enterprise certification layer.
    Read-only evaluation.
    """

    def __init__(
        self,
        confidence_score: float,
        integrity_score: float,
        drift_detected: bool,
        governance_state: str
    ):
        self.confidence = confidence_score
        self.integrity = integrity_score
        self.drift = drift_detected
        self.governance = governance_state.upper()

    def certify(self):
        """
        Returns:
        {
            "level": "L1-L5",
            "enterprise_ready": bool,
            "explanation": {...}
        }
        """

        if self.integrity < 70:
            level = "L1"

        elif self.integrity >= 70 and self.confidence < 60:
            level = "L2"

        elif self.integrity >= 80 and self.confidence >= 70 and self.drift:
            level = "L3"

        elif (
            self.integrity >= 85
            and self.confidence >= 80
            and self.governance == "SAFE"
        ):
            level = "L4"

        elif (
            self.integrity >= 90
            and self.confidence >= 85
            and not self.drift
            and self.governance == "AUTO"
        ):
            level = "L5"

        else:
            level = "L3"

        enterprise_ready = level in ["L4", "L5"]

        return {
            "level": level,
            "enterprise_ready": enterprise_ready,
            "explanation": {
                "confidence_score": self.confidence,
                "integrity_score": self.integrity,
                "drift_detected": self.drift,
                "governance_state": self.governance,
                "rule_applied": level
            }
        }