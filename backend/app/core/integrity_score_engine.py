from datetime import datetime, timedelta

class DeterministicIntegrityScoreEngine:

    def __init__(self, drift_score, instability_index,
                 high_severity_count, governance_state):

        self.drift_score = drift_score
        self.instability_index = instability_index
        self.high_severity_count = high_severity_count
        self.governance_state = governance_state

    def _drift_penalty(self):
        if self.drift_score <= 0.10:
            return 0
        elif self.drift_score <= 0.25:
            return 5
        elif self.drift_score <= 0.40:
            return 10
        return 20

    def _instability_penalty(self):
        if self.instability_index <= 1:
            return 0
        elif self.instability_index == 2:
            return 5
        elif self.instability_index == 3:
            return 10
        return 20

    def _mitigation_penalty(self):
        if self.high_severity_count == 0:
            return 0
        elif self.high_severity_count <= 2:
            return 5
        elif self.high_severity_count <= 5:
            return 10
        return 15

    def _governance_penalty(self):
        if self.governance_state == "SAFE":
            return 0
        elif self.governance_state == "REVIEW":
            return 10
        return 15

    def _classify(self, score):
        if score >= 90:
            return "EXCELLENT"
        elif score >= 75:
            return "STABLE"
        elif score >= 60:
            return "WATCHLIST"
        elif score >= 40:
            return "DEGRADED"
        return "CRITICAL"

    def compute(self):

        drift_penalty = self._drift_penalty()
        instability_penalty = self._instability_penalty()
        mitigation_penalty = self._mitigation_penalty()
        governance_penalty = self._governance_penalty()

        score = 100 - (
            drift_penalty
            + instability_penalty
            + mitigation_penalty
            + governance_penalty
        )

        score = max(score, 0)

        return {
            "integrity_score": score,
            "classification": self._classify(score),
            "drift_penalty": drift_penalty,
            "instability_penalty": instability_penalty,
            "mitigation_penalty": mitigation_penalty,
            "governance_penalty": governance_penalty,
        }