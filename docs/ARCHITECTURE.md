# Architecture & design decisions

## Why this shape

RCSA is a governance process, not a data pipeline. The failure mode of "AI for risk management" is an LLM that produces fluent but unauditable assessments. This project inverts that: agents handle the *labor* of the lifecycle (drafting risk statements, mapping controls, explaining movements, synthesizing insights) while three things stay outside the model's control:

1. **Scores** — computed by `rcsa/scoring.py`, a pure-Python 5×5 engine. Same inputs, same outputs, every run. An examiner can re-derive any rating in the report by hand.
2. **Stage progression** — the orchestrator must stop at seven human validation points, mirroring first-line self-assessment challenged by a second line.
3. **Persistence** — an Omnigent policy (`rcsa/policies.py:human_gate`) pauses the run at the framework layer before `save_assessment` executes. Even a misbehaving model cannot finalize an assessment without sign-off. A companion policy writes every tool call/result to `output/audit_log.jsonl`.

## Why Omnigent

- **Sub-agents as first-class tools.** The seven stage agents are declared in one YAML (`agents/rcsa_orchestrator.yaml`) as `type: agent` tools with scoped prompts and inherited tools — no orchestration code to maintain.
- **Policies at the meta-harness layer.** Guardrails (approval gates, cost budgets, audit hooks) are enforced by the runner, not requested politely in the prompt. This maps directly to how risk teams think about controls: mechanism over intention.
- **Credential flexibility.** Runs on a Claude subscription, an API key, or any compatible gateway — nothing in the spec pins a vendor account.
- **Observability.** The web UI shows each sub-agent's session live; a reviewer can watch stage 4 challenge unfold rather than trusting a log.

## Scoring model

- **Inherent** = impact × likelihood (each 1–5), banded: ≤4 Low, ≤9 Moderate, ≤14 High, ≥15 Critical. Bands use upper bounds so fractional residual scores band correctly.
- **Residual** = inherent × min effectiveness factor among mapped controls (Effective 0.4, Partially Effective 0.7, Ineffective 1.0). A risk with no mapped control keeps its full inherent score and is flagged as a **control gap**.
- **KRI status** = value vs. green/amber/red thresholds; direction (higher-is-worse vs. lower-is-worse) inferred from threshold ordering.
- **Issue triggers** (appetite thresholds): residual High/Critical → remediation issue; control gap → control-design issue; any Ineffective control → remediation issue.

Choosing min (best control) rather than a blend is deliberate and simple; a production system would weight preventive vs. detective controls and consider coverage. The point is that the choice is *visible and testable*, not buried in a prompt.

## Two execution modes, one lifecycle

| | Mock mode (`rcsa/pipeline.py`) | Agent mode (Omnigent) |
|---|---|---|
| Reasoning | Deterministic rules | Claude sub-agents |
| Scoring | `rcsa/scoring.py` | Same, via function tools |
| Human gates | CLI prompt per stage (`--auto` to skip) | Live approval in Omnigent UI + framework policy |
| Needs | Python 3.10+ | Omnigent + Claude credential |
| Use | Demos, CI, reproducibility | The actual showcase |

Both modes read the same `data/` and write the same `output/` shapes, so the mock run doubles as a regression baseline for the agent run.

## The dynamic-refresh loop

Stage 7 is what makes this a *lifecycle* rather than an annual exercise. The Monitoring Agent evaluates the KRI feed and regulatory signals, then emits **targeted refresh triggers** — pointers to specific risks/processes that need reassessment. In a production build these would enqueue a partial re-run of stages 1–6 scoped to the affected risks; here they are recorded in the assessment output to close the loop conceptually.

## Known simplifications

- Impact/likelihood come pre-seeded in the taxonomy; a fuller build would have the Inherent Risk Agent propose them from loss-event history and the human calibrate.
- Single assessment period; no versioning/trending of assessments across cycles.
- Issue lifecycle stops at creation (no tracking-to-closure workflow).
- The refresh trigger does not yet auto-launch a scoped re-run.

Each is a natural phase-2 item and a good interview discussion point.
