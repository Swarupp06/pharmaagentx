from dataclasses import dataclass

@dataclass(frozen=True)
class ConfidenceAdvisory:
    confidence_score: float
    confidence_band: str
    advisory_level: str
    message: str
    explanation: str
    requires_attention: bool


class ConfidenceAdvisoryEngine:

    def generate(self, confidence_score: float) -> ConfidenceAdvisory:

        if confidence_score >= 0.85:
            band = "VERY_HIGH"
            level = "INFO"
            attention = False
            message = "System operating with very high certainty."
            explanation = (
                "Historical patterns, inventory levels, and risk parameters "
                "align strongly with predicted demand."
            )

        elif confidence_score >= 0.70:
            band = "HIGH"
            level = "INFO"
            attention = False
            message = "System operating with high confidence."
            explanation = (
                "Minor variability detected but within deterministic tolerance bounds."
            )

        elif confidence_score >= 0.50:
            band = "MODERATE"
            level = "REVIEW"
            attention = True
            message = "Moderate confidence detected."
            explanation = (
                "Forecast deviation or demand volatility approaching review threshold."
            )

        elif confidence_score >= 0.30:
            band = "LOW"
            level = "REVIEW"
            attention = True
            message = "Low confidence in current prediction stability."
            explanation = (
                "Multiple deterministic risk factors affecting forecast reliability."
            )

        else:
            band = "CRITICAL"
            level = "ALERT"
            attention = True
            message = "Critical confidence degradation detected."
            explanation = (
                "Significant drift or anomalous pattern divergence identified."
            )

        return ConfidenceAdvisory(
            confidence_score=round(confidence_score, 4),
            confidence_band=band,
            advisory_level=level,
            message=message,
            explanation=explanation,
            requires_attention=attention
        )