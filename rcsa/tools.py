"""Python function tools exposed to the Omnigent agents.

Each function is registered in agents/rcsa_orchestrator.yaml as a
`type: function` tool. The agents call these for data access and for all
scoring, so numbers stay deterministic and auditable — the LLM never invents
a score.
"""

from __future__ import annotations

import json
from pathlib import Path

from rcsa import scoring

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"


def _load(name: str) -> dict:
    return json.loads((DATA_DIR / name).read_text())


def load_process_inventory() -> dict:
    """Return the business-process inventory in scope for this RCSA cycle."""
    return _load("processes.json")


def load_risk_taxonomy() -> dict:
    """Return the risk taxonomy with candidate risk statements per process."""
    return _load("risk_taxonomy.json")


def load_controls_library() -> dict:
    """Return the GRC controls library with effectiveness ratings."""
    return _load("controls_library.json")


def load_kri_feed() -> dict:
    """Return the current KRI feed and regulatory signals."""
    return _load("kri_feed.json")


def score_inherent_risk(impact: int, likelihood: int) -> dict:
    """Deterministic 5x5 inherent-risk score. impact and likelihood are 1-5."""
    return scoring.inherent_score(impact, likelihood)


def score_residual_risk(impact: int, likelihood: int, control_effectiveness: list[str]) -> dict:
    """Deterministic residual score: inherent adjusted by mapped-control effectiveness.

    control_effectiveness: list of ratings, e.g. ["Effective", "Partially Effective"].
    """
    inherent = scoring.inherent_score(impact, likelihood)
    residual = scoring.residual_score(inherent, control_effectiveness)
    return {"inherent": inherent, "residual": residual}


def evaluate_kri(value: float, green: float, amber: float, red: float) -> dict:
    """Deterministic KRI RAG status from thresholds."""
    return {"status": scoring.kri_status(value, green, amber, red)}


def save_assessment(assessment_json: str) -> dict:
    """Persist the final assessment record to output/rcsa_assessment.json."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / "rcsa_assessment.json"
    # Validate it's real JSON before writing.
    parsed = json.loads(assessment_json)
    path.write_text(json.dumps(parsed, indent=2))
    return {"saved_to": str(path)}
