"""Mock-mode pipeline: the full 7-stage RCSA lifecycle, no LLM required.

Runs the same stages the Omnigent agents run, using deterministic rules in
place of LLM reasoning. Each stage ends at a human validation point; pass
--auto to approve all gates non-interactively (demo mode).

Usage:
    python -m rcsa.pipeline --auto
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from rcsa import scoring, tools

STAGES = [
    "1. Ingest Documentation & Identify Risks",
    "2. Propose Mitigative Controls",
    "3. Assess Inherent Risks",
    "4. Assess Residual Risks",
    "5. Trigger Issues & Validate Outcomes",
    "6. Synthesize Results & Validate Reasonability",
    "7. Detect Changes & Refresh Dynamically",
]


def gate(stage: str, summary: str, auto: bool) -> None:
    """Human validation point at the end of each stage."""
    print(f"\n{'=' * 70}\n{stage}\n{'-' * 70}\n{summary}")
    if auto:
        print("[human validation point] auto-approved (--auto)")
        return
    answer = input("[human validation point] approve and continue? [y/N] ").strip().lower()
    if answer != "y":
        print("Stopped at human validation point.")
        sys.exit(1)


def run(auto: bool = False) -> dict:
    processes = tools.load_process_inventory()
    taxonomy = tools.load_risk_taxonomy()
    controls = tools.load_controls_library()
    kri_feed = tools.load_kri_feed()

    # Stage 1 — Ingestion Agent: identify risks per in-scope process.
    risks = [dict(r) for r in taxonomy["risks"]]
    by_process: dict[str, list] = {}
    for r in risks:
        by_process.setdefault(r["process_id"], []).append(r["id"])
    gate(
        STAGES[0],
        f"Identified {len(risks)} risks across {len(processes['processes'])} processes: "
        + ", ".join(f"{p}({len(ids)})" for p, ids in sorted(by_process.items())),
        auto,
    )

    # Stage 2 — Control Integration Layer: map controls, flag gaps.
    control_map: dict[str, list[dict]] = {r["id"]: [] for r in risks}
    for c in controls["controls"]:
        for rid in c["risk_ids"]:
            if rid in control_map:
                control_map[rid].append(c)
    gaps = [rid for rid, cs in control_map.items() if not cs]
    weak = [rid for rid, cs in control_map.items() if cs and all(c["effectiveness"] != "Effective" for c in cs)]
    gate(
        STAGES[1],
        f"Mapped {sum(len(cs) for cs in control_map.values())} controls to {len(risks)} risks. "
        f"Unmitigated risks: {gaps or 'none'}. Risks with no Effective control: {weak or 'none'}.",
        auto,
    )

    # Stage 3 — Inherent Risk Agent: deterministic 5x5 scoring.
    for r in risks:
        r["inherent"] = scoring.inherent_score(r["impact"], r["likelihood"])
    high_inherent = [r["id"] for r in risks if r["inherent"]["rating"] in ("High", "Critical")]
    gate(
        STAGES[2],
        f"Inherent ratings assigned. High/Critical: {high_inherent}.",
        auto,
    )

    # Stage 4 — Residual Risk Agent: adjust by control effectiveness.
    for r in risks:
        effectiveness = [c["effectiveness"] for c in control_map[r["id"]]]
        r["residual"] = scoring.residual_score(r["inherent"], effectiveness)
    high_residual = [r["id"] for r in risks if r["residual"]["rating"] in ("High", "Critical")]
    gate(
        STAGES[3],
        f"Residual ratings assigned. High/Critical residual: {high_residual or 'none'}.",
        auto,
    )

    # Stage 5 — Issue Trigger Agent: thresholds -> issues.
    issues = []
    for r in risks:
        if r["residual"]["rating"] in ("High", "Critical"):
            issues.append(
                {
                    "id": f"ISS-{len(issues) + 1:03d}",
                    "risk_id": r["id"],
                    "severity": r["residual"]["rating"],
                    "reason": "Residual risk above appetite (High/Critical).",
                    "action": "Open remediation plan; assign owner; 90-day due date.",
                }
            )
        if r["residual"]["control_gap"]:
            issues.append(
                {
                    "id": f"ISS-{len(issues) + 1:03d}",
                    "risk_id": r["id"],
                    "severity": "High",
                    "reason": "No mitigating control mapped (control gap).",
                    "action": "Design and implement control; interim compensating measures.",
                }
            )
    for c in controls["controls"]:
        if c["effectiveness"] == "Ineffective":
            issues.append(
                {
                    "id": f"ISS-{len(issues) + 1:03d}",
                    "risk_id": ", ".join(c["risk_ids"]),
                    "severity": "Medium",
                    "reason": f"Control {c['id']} ({c['name']}) rated Ineffective.",
                    "action": "Remediate control design/operation; retest within 60 days.",
                }
            )
    gate(STAGES[4], f"{len(issues)} issues auto-triggered: {[i['id'] for i in issues]}.", auto)

    # Stage 6 — Insight Agent: synthesize results.
    top = sorted(risks, key=lambda r: r["residual"]["score"], reverse=True)[:3]
    insights = {
        "top_residual_risks": [
            {"id": r["id"], "statement": r["statement"], "residual": r["residual"]["rating"], "score": r["residual"]["score"]}
            for r in top
        ],
        "control_gaps": gaps,
        "risks_without_effective_control": weak,
        "themes": [
            "Data quality in loan acquisition remains the largest residual exposure.",
            "Counterparty early-warning coverage is only partially effective while watchlist volume rises.",
            "Disclosure failover capability is a known-ineffective control pending remediation.",
        ],
    }
    gate(
        STAGES[5],
        "Top residual risks: " + ", ".join(f"{t['id']} ({t['residual']}, {t['score']})" for t in insights["top_residual_risks"]),
        auto,
    )

    # Stage 7 — Monitoring Agent: KRIs + regulatory signals -> refresh triggers.
    kri_results = []
    for k in kri_feed["kris"]:
        status = scoring.kri_status(k["value"], k["green"], k["amber"], k["red"])
        kri_results.append({**k, "status": status})
    refresh_triggers = [
        {"type": "KRI", "id": k["id"], "risk_id": k["risk_id"], "status": k["status"], "trend": k["trend"]}
        for k in kri_results
        if k["status"] in ("Amber", "Red")
    ] + [
        {"type": "Regulatory", "id": s["id"], "summary": s["summary"], "affected_processes": s["affected_processes"]}
        for s in kri_feed["regulatory_signals"]
    ]
    gate(
        STAGES[6],
        f"{sum(1 for k in kri_results if k['status'] != 'Green')} KRIs breaching + "
        f"{len(kri_feed['regulatory_signals'])} regulatory signal(s) -> {len(refresh_triggers)} targeted refresh trigger(s).",
        auto,
    )

    assessment = {
        "assessment_period": processes["assessment_period"],
        "business_unit": processes["business_unit"],
        "generated": date.today().isoformat(),
        "mode": "mock (deterministic, no LLM)",
        "risk_register": risks,
        "control_map": {rid: [c["id"] for c in cs] for rid, cs in control_map.items()},
        "issues": issues,
        "insights": insights,
        "kri_results": kri_results,
        "refresh_triggers": refresh_triggers,
    }
    tools.OUTPUT_DIR.mkdir(exist_ok=True)
    out = tools.OUTPUT_DIR / "rcsa_assessment.json"
    out.write_text(json.dumps(assessment, indent=2))
    write_report(assessment, tools.OUTPUT_DIR / "rcsa_report.md")
    print(f"\nAssessment saved: {out}")
    print(f"Report saved:     {tools.OUTPUT_DIR / 'rcsa_report.md'}")
    return assessment


def write_report(a: dict, path: Path) -> None:
    lines = [
        f"# RCSA Report — {a['business_unit']}",
        f"\nPeriod: {a['assessment_period']} · Generated: {a['generated']} · Mode: {a['mode']}",
        "\n## Risk register\n",
        "| Risk | Process | Inherent | Residual | Controls | Gap |",
        "|---|---|---|---|---|---|",
    ]
    for r in a["risk_register"]:
        lines.append(
            f"| {r['id']} | {r['process_id']} | {r['inherent']['rating']} ({r['inherent']['score']}) "
            f"| {r['residual']['rating']} ({r['residual']['score']}) "
            f"| {', '.join(a['control_map'][r['id']]) or '—'} "
            f"| {'⚠️' if r['residual']['control_gap'] else ''} |"
        )
    lines += ["\n## Issues\n", "| Issue | Risk | Severity | Reason |", "|---|---|---|---|"]
    for i in a["issues"]:
        lines.append(f"| {i['id']} | {i['risk_id']} | {i['severity']} | {i['reason']} |")
    lines += ["\n## KRI status\n", "| KRI | Value | Status | Trend |", "|---|---|---|---|"]
    for k in a["kri_results"]:
        lines.append(f"| {k['name']} | {k['value']} {k['unit']} | {k['status']} | {k['trend']} |")
    lines += ["\n## Targeted refresh triggers\n"]
    for t in a["refresh_triggers"]:
        if t["type"] == "KRI":
            lines.append(f"- KRI {t['id']} ({t['status']}, {t['trend']}) → refresh risk {t['risk_id']}")
        else:
            lines.append(f"- Regulatory {t['id']} → refresh processes {', '.join(t['affected_processes'])}: {t['summary']}")
    lines += ["\n## Top residual risks\n"]
    for t in a["insights"]["top_residual_risks"]:
        lines.append(f"- **{t['id']}** ({t['residual']}, {t['score']}): {t['statement']}")
    lines += ["\n## Themes\n"] + [f"- {th}" for th in a["insights"]["themes"]]
    path.write_text("\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the RCSA lifecycle in mock mode.")
    parser.add_argument("--auto", action="store_true", help="Auto-approve all human validation points.")
    args = parser.parse_args()
    run(auto=args.auto)


if __name__ == "__main__":
    main()
