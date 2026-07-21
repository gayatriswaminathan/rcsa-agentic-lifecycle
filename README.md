# Agentic RCSA Lifecycle

An autonomous, multi-agent **Risk and Control Self-Assessment (RCSA)** workflow with human-in-the-loop controls at every stage — built on [Omnigent](https://omnigent.ai), the open-source agent meta-harness from Databricks.

A central orchestrator agent manages seven specialist sub-agents across the full RCSA lifecycle: risk identification, control mapping, inherent and residual scoring, issue triggering, insight synthesis, and continuous monitoring. Every stage ends at a **human validation point**, and every score comes from a **deterministic, auditable scoring engine** — the LLM reasons and explains; it never invents a number.

> **The example scenario:** a large mortgage company that buys home loans from banks and lenders. Four everyday business areas are assessed: checking that incoming loans meet standards, keeping an eye on the financial health of the lenders it buys from, publishing accurate monthly reports to investors, and making sure borrowers are protected when their loan servicing moves from one company to another. All names, numbers, and data are made up for the demo.

## What it produces

Every cycle ends with three artifacts — sample outputs from a real run are committed in [`output/`](output/):

- **[The RCSA report](output/rcsa_report.md)** — a readable summary for a risk committee: the risk register with before/after-controls ratings, issues raised, warning-indicator status, and what to re-check next. *Start here.*
- **[The assessment record](output/rcsa_assessment.json)** — the same results as structured data, ready to load into a GRC system.
- **The audit log** (generated at run time) — every action the agents took, timestamped, for reviewers and auditors.

A taste of the report:

| Risk | Before controls | After controls | Outcome |
|---|---|---|---|
| Bad loan data from lenders | High (16) | Moderate (6.4) | mitigated by automated validation checks |
| Disclosure batch failure | Moderate (8) | Moderate (8.0) | **issue raised** — backup process rated ineffective |
| Late detection of a lender in financial trouble | Critical (15) | Moderate (6.0) | flagged for targeted re-review (rising watchlist) |

## Architecture

![RCSA agentic lifecycle architecture](docs/images/architecture.svg)

### Enterprise deployment view

The prototype reads local JSON; in an enterprise deployment those files are stand-ins for the GRC platform. Archer stays the system of record — agents read scope from it, write results to a staging application, and humans promote records inside Archer itself:

![Enterprise deployment and Archer integration](docs/images/enterprise-integration.svg)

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
