"""Deterministic risk-scoring engine.

Agents reason and explain; the math stays deterministic and auditable.
5x5 impact x likelihood matrix for inherent risk; residual risk adjusts the
inherent score by the effectiveness of mapped controls.
"""

from __future__ import annotations

# Upper-bound bands so fractional residual scores land correctly.
RATING_BANDS = [
    (4, "Low"),
    (9, "Moderate"),
    (14, "High"),
    (25, "Critical"),
]

# Multiplier applied to the inherent score. Lower = stronger mitigation.
EFFECTIVENESS_FACTOR = {
    "Effective": 0.4,
    "Partially Effective": 0.7,
    "Ineffective": 1.0,
}


def band(score: float) -> str:
    for hi, label in RATING_BANDS:
        if score <= hi:
            return label
    return "Critical"


def inherent_score(impact: int, likelihood: int) -> dict:
    if not (1 <= impact <= 5 and 1 <= likelihood <= 5):
        raise ValueError("impact and likelihood must be 1-5")
    score = impact * likelihood
    return {"impact": impact, "likelihood": likelihood, "score": score, "rating": band(score)}


def residual_score(inherent: dict, control_effectiveness: list[str]) -> dict:
    """Residual = inherent x best (lowest) effectiveness factor among mapped controls.

    A risk with no mapped controls keeps its full inherent score and is flagged
    as a control gap.
    """
    if control_effectiveness:
        factor = min(EFFECTIVENESS_FACTOR.get(e, 1.0) for e in control_effectiveness)
        gap = False
    else:
        factor = 1.0
        gap = True
    score = round(inherent["score"] * factor, 1)
    return {
        "score": score,
        "rating": band(score),
        "mitigation_factor": factor,
        "control_gap": gap,
    }


def kri_status(value: float, green: float, amber: float, red: float) -> str:
    """Thresholds are breach levels; direction inferred from ordering."""
    ascending = red >= green
    if ascending:
        if value >= red:
            return "Red"
        if value >= amber:
            return "Amber"
        return "Green"
    if value <= red:
        return "Red"
    if value <= amber:
        return "Amber"
    return "Green"
