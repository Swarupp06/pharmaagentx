"""Health score calculator – computes AI health score for a patient."""
from typing import List


def compute_health_score(
    adherence_score: float,
    allergy_conflicts: int,
    chronic_conditions: List[str],
    current_medications: List[str],
    active_orders: int,
) -> int:
    """
    Compute a 0-100 health score for a patient.

    Scoring model:
    - Base: 100
    - Adherence (weight 40%): adherence_score / 100 * 40
    - Allergy conflicts penalty: -10 per conflict
    - Chronic conditions: -5 per condition (max -30)
    - Medication burden: -2 per concurrent medication (max -20)
    - Active orders bonus: +5 (patient is actively managing health)

    Returns:
        Integer score clamped to [0, 100].
    """
    score = 40.0  # adherence component

    # Adherence contribution (40 pts)
    score += (adherence_score / 100.0) * 40.0

    # Chronic conditions penalty (max 30 pts)
    chronic_penalty = min(30, len(chronic_conditions) * 5)
    score -= chronic_penalty

    # Medication load penalty (max 20 pts)
    med_penalty = min(20, len(current_medications) * 2)
    score -= med_penalty

    # Allergy conflict penalty
    score -= allergy_conflicts * 10

    # Active management bonus
    if active_orders > 0:
        score = min(score + 5, 100)

    return max(0, min(100, int(score)))
