# RCSA Report — Single-Family Mortgage Operations (synthetic)

Period: 2026-Q3 · Generated: 2026-07-21 · Mode: mock (deterministic, no LLM)

## Risk register

| Risk | Process | Inherent | Residual | Controls | Gap |
|---|---|---|---|---|---|
| R-001 | P-001 | Critical (16) | Moderate (6.4) | C-101, C-102 |  |
| R-002 | P-001 | Critical (15) | Moderate (6.0) | C-103, C-104 |  |
| R-003 | P-001 | High (10) | Moderate (7.0) | C-105 |  |
| R-004 | P-002 | Critical (15) | Moderate (6.0) | C-106, C-107 |  |
| R-005 | P-002 | High (12) | Moderate (8.4) | C-108 |  |
| R-006 | P-003 | Critical (15) | Moderate (6.0) | C-109, C-110 |  |
| R-007 | P-003 | Moderate (8) | Moderate (8.0) | C-111 |  |
| R-008 | P-004 | High (12) | Moderate (4.8) | C-112 |  |
| R-009 | P-004 | Moderate (8) | Low (3.2) | C-113 |  |
| R-010 | P-001 | Moderate (6) | Low (2.4) | C-114 |  |

## Issues

| Issue | Risk | Severity | Reason |
|---|---|---|---|
| ISS-001 | R-007 | Medium | Control C-111 (Disclosure batch failover runbook and monthly dry-run) rated Ineffective. |

## KRI status

| KRI | Value | Status | Trend |
|---|---|---|---|
| Loan data critical-defect rate | 3.8 % | Amber | rising |
| AUS model population-stability index | 0.12 PSI | Green | stable |
| Counterparties on early-warning watchlist | 14 count | Amber | rising |
| Monitoring reviews past SLA | 9 % | Green | improving |
| Disclosure restatements (trailing 12m) | 2 count | Amber | stable |
| Transfers with incomplete borrower notification | 1 count | Amber | stable |

## Targeted refresh triggers

- KRI K-01 (Amber, rising) → refresh risk R-001
- KRI K-03 (Amber, rising) → refresh risk R-004
- KRI K-05 (Amber, stable) → refresh risk R-006
- KRI K-06 (Amber, stable) → refresh risk R-008
- Regulatory REG-01 → refresh processes P-004: Regulator advisory on servicing-transfer borrower protections; enhanced expectations for transfer oversight.

## Top residual risks

- **R-005** (Moderate, 8.4): Counterparty monitoring reviews are not completed on schedule, leaving eligibility status stale.
- **R-007** (Moderate, 8.0): Disclosure publication misses regulatory deadlines due to processing failures in the disclosure engine.
- **R-003** (Moderate, 7.0): Underwriting overlays applied inconsistently across applicant populations create fair-lending compliance exposure.

## Themes

- Data quality in loan acquisition remains the largest residual exposure.
- Counterparty early-warning coverage is only partially effective while watchlist volume rises.
- Disclosure failover capability is a known-ineffective control pending remediation.
