from typing import Dict


class ConfidenceEngine:
    """
    Deterministic Confidence Scoring Engine
    Step 46 — Observational Layer

    Produces:
        - Bounded 0–100 score
        - Explainable breakdown
        - No randomness
        - No side effects
    """

    @staticmethod
    def calculate_confidence(
        risk_score: float,
        drift_detected: bool,
        multiplier: float,
        system_mode: str
    ) -> Dict:
        """
        Deterministic confidence calculation.
        """

        base_score = 100

        # Risk Impact
        risk_impact = risk_score * 0.4

        # Drift penalty
        drift_penalty = 15 if drift_detected else 0

        # Multiplier instability penalty
        multiplier_penalty = abs(multiplier - 1.0) * 30

        # Mode modifier
        if system_mode == "SAFE":
            mode_modifier = 5
        elif system_mode == "AUTO":
            mode_modifier = -5
        else:  # REVIEW
            mode_modifier = 0

        raw_score = (
            base_score
            - risk_impact
            - drift_penalty
            - multiplier_penalty
            + mode_modifier
        )

        # Hard bounds
        bounded_score = max(0, min(100, round(raw_score)))

        return {
            "confidence_score": bounded_score,
            "explanation": {
                "base": base_score,
                "risk_impact": risk_impact,
                "drift_penalty": drift_penalty,
                "multiplier_penalty": multiplier_penalty,
                "mode_modifier": mode_modifier,
            }
        }