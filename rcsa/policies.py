"""Omnigent policies for the RCSA orchestrator.

Human-in-the-loop gates and audit logging at the meta-harness layer —
enforced by the framework, not by prompt instructions.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

AUDIT_LOG = Path(__file__).resolve().parent.parent / "output" / "audit_log.jsonl"

# Tool calls that advance the lifecycle past a human validation point.
GATED_TOOLS = {"save_assessment"}


def audit_trail(event: dict) -> dict | None:
    """Append every tool call to an audit log (JSONL). Never blocks.

    Registered with `on: [tool_call, tool_result]` so both the request and the
    outcome of every agent action are recorded — the evidence trail an
    operational-risk reviewer expects.
    """
    AUDIT_LOG.parent.mkdir(exist_ok=True)
    record = {"ts": time.time(), **{k: str(v)[:500] for k, v in event.items()}}
    with AUDIT_LOG.open("a") as f:
        f.write(json.dumps(record) + "\n")
    return None  # allow


def human_gate(event: dict) -> dict | None:
    """Pause for human approval before finalizing the assessment.

    Returns an 'ask' decision for gated tools so the run pauses in the
    Omnigent UI until a human approves — the framework-level equivalent of
    the diagram's final Human Validation Point.
    """
    tool = event.get("tool_name") or event.get("name", "")
    if tool in GATED_TOOLS:
        return {
            "decision": "ask",
            "reason": "Human validation point: final assessment requires sign-off before persistence.",
        }
    return None  # allow
