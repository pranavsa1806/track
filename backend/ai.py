"""Rule-based, explainable risk scoring for inspections."""

from datetime import datetime
from typing import List, Tuple

from .models import InspectionLog, ItemMaster


def _severity_score(severity: str) -> int:
    """Map severity label to a numeric score."""
    mapping = {"LOW": 10, "MEDIUM": 40, "HIGH": 70}
    return mapping.get(severity.upper(), 20)


def calculate_risk(
    item: ItemMaster, new_inspection: InspectionLog, historical: List[InspectionLog]
) -> Tuple[float, str, str]:
    """
    Produce risk score, level, and recommendation using transparent rules:
    - Base score from severity.
    - Add 15 if warranty expired.
    - Add 10 if more than 3 inspections exist (repeated issues).
    - Add 5 if last inspection was within 7 days (recurring).
    """
    score = _severity_score(new_inspection.severity)

    today = datetime.utcnow().date()
    if item.warranty_upto < today:
        score += 15

    if len(historical) >= 3:
        score += 10

    if historical:
        recent = max(log.inspection_date for log in historical)
        if (today - recent.date()).days <= 7:
            score += 5

    # Clamp score to 0-100 range.
    score = max(0, min(100, score))

    if score >= 70:
        level = "HIGH"
        recommendation = "Immediate engineer review and possible replacement."
    elif score >= 40:
        level = "MEDIUM"
        recommendation = "Schedule maintenance; monitor in next inspection cycle."
    else:
        level = "LOW"
        recommendation = "No immediate action; continue routine checks."

    return score, level, recommendation
