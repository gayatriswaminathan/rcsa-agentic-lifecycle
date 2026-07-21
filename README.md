# Agentic RCSA Lifecycle

An autonomous, multi-agent **Risk and Control Self-Assessment (RCSA)** workflow with human-in-the-loop controls at every stage — built on [Omnigent](https://omnigent.ai), the open-source agent meta-harness from Databricks.

A central orchestrator agent manages seven specialist sub-agents across the full RCSA lifecycle: risk identification, control mapping, inherent and residual scoring, issue triggering, insight synthesis, and continuous monitoring. Every stage ends at a **human validation point**, and every score comes from a **deterministic, auditable scoring engine** — the LLM reasons and explains; it never invents a number.

> Domain scenario: single-family mortgage operations at a housing-finance enterprise (loan acquisition & automated underwriting, seller/servicer counterparty monitoring, MBS disclosure reporting, servicing transfer oversight). All data is synthetic.

## Architecture

```mermaid
flowchart TB
    O[RCSA Orchestrator Agent<br/>decision logic · escalation · human-in-the-loop]

    subgraph lifecycle [Seven-stage lifecycle]
        direction LR
        A1[1 Ingestion Agent<br/>identify risks] --> A2[2 Control Mapper<br/>map GRC controls]
        A2 --> A3[3 Inherent Risk Agent<br/>5x5 scoring]
        A3 --> A4[4 Residual Risk Agent<br/>effectiveness-adjusted]
        A4 --> A5[5 Issue Trigger Agent<br/>threshold breaches]
        A5 --> A6[6 Insight Agent<br/>explainable synthesis]
        A6 --> A7[7 Monitoring Agent<br/>KRIs · reg signals]
        A7 -.targeted refresh.-> A1
    end

    O --> lifecycle

    subgraph det [Deterministic core - no LLM]
        S[Scoring engine<br/>rcsa/scoring.py]
        D[(Synthetic data<br/>processes · risks · controls · KRIs)]
    end

    lifecycle --> S
    lifecycle --> D

    subgraph hitl [Human validation points]
        H[Stage gates: approve / challenge / rectify<br/>+ framework-level sign-off policy before persistence]
    end

    lifecycle --> H

    O --> OUT[output/rcsa_assessment.json<br/>output/rcsa_report.md<br/>output/audit_log.jsonl]
```

Each stage pauses for human validation, mirroring how a second-line operational-risk function actually challenges a first-line self-assessment:

| Stage | Agent | Human validates |
|---|---|---|
| 1. Ingest & identify risks | Ingestion Agent | Completeness of data sources and risk statements |
| 2. Propose mitigative controls | Control Mapper | Mappings and confirmed gaps |
| 3. Assess inherent risks | Inherent Risk Agent | Ratings and key assumptions |
| 4. Assess residual risks | Residual Risk Agent | Outcomes; challenge to drivers |
| 5. Trigger issues | Issue Trigger Agent | Flagged issues, root cause, severity, next steps |
| 6. Synthesize results | Insight Agent | Rationale and reasonability before finalization |
| 7. Detect changes & refresh | Monitoring Agent | Prioritization of targeted reassessment |

## Design principles

**Deterministic scoring, explainable reasoning.** Risk ratings are computed by `rcsa/scoring.py` (5×5 impact × likelihood matrix; residual = inherent × best mapped-control effectiveness factor). Agents call these as tools and explain the results — so every number in the final report is reproducible and auditable, which is what a regulated enterprise requires of AI-assisted risk processes.

**Human-in-the-loop by mechanism, not by prompt.** Stage gates live in the orchestrator's workflow, and the final sign-off is enforced by an Omnigent *policy* (`rcsa/policies.py`) at the framework layer — the run pauses before the assessment can be persisted, regardless of what the model decides. A second policy writes every tool call and result to `output/audit_log.jsonl` as an evidence trail.

**Runs with or without an LLM.** Mock mode executes the identical seven-stage lifecycle with deterministic rules — no credentials, no cost, demo-safe. Agent mode runs the same stages with Claude-powered reasoning through Omnigent.

## Quick start — mock mode (no LLM, no setup)

```bash
git clone https://github.com/gayatriswaminathan/rcsa-agentic-lifecycle.git
cd rcsa-agentic-lifecycle
python3 -m rcsa.pipeline            # interactive: approve each stage gate
python3 -m rcsa.pipeline --auto     # demo: auto-approve all gates
```

Outputs land in `output/`: a full assessment record (`rcsa_assessment.json`) and a board-style report (`rcsa_report.md`) with the risk register, issues, KRI status, and targeted refresh triggers.

## Agent mode — Omnigent + Claude

1. Install Omnigent (needs Python 3.12+, Node 22+):

   ```bash
   curl -fsSL https://raw.githubusercontent.com/omnigent-ai/omnigent/main/scripts/install_oss.sh | sh
   ```

2. Connect a Claude credential — a Claude Pro/Max subscription (via the `claude` CLI login) or an Anthropic API key:

   ```bash
   omnigent setup
   ```

3. Run the orchestrator from the repo root:

   ```bash
   omnigent run agents/rcsa_orchestrator.yaml
   ```

   The session opens in your terminal and in a web UI at `http://localhost:6767`, where you can watch each sub-agent work and approve the human validation gates live.

## Repository layout

```
agents/rcsa_orchestrator.yaml   Omnigent spec: orchestrator + 7 sub-agents + policies
rcsa/scoring.py                 Deterministic scoring engine (the auditable core)
rcsa/tools.py                   Function tools the agents call (data access + scoring)
rcsa/policies.py                Framework-level guardrails: audit trail, final sign-off
rcsa/pipeline.py                Mock-mode runner: full lifecycle, no LLM
data/                           Synthetic processes, risk taxonomy, controls, KRI feed
output/                         Generated assessment, report, audit log
docs/ARCHITECTURE.md            Design rationale and decisions
```

## What a sample run finds

On the bundled synthetic data: 10 risks across 4 processes; 7 rate High/Critical inherent, all reduce below High residual after control adjustment; 1 issue auto-triggers (an Ineffective disclosure-failover control); 4 KRIs breach thresholds and combine with a regulatory advisory to produce 5 targeted refresh triggers — closing the loop back to stage 1 for just the affected risks, rather than a full-cycle reassessment.

---

*Synthetic-data portfolio project. Not affiliated with any enterprise; no proprietary data or processes.*
