# Project charter and checkpoint

Status: G01 accepted 2026-12-13; governance active; D01 documentary assessment completed, empirical feasibility blocked. No analytical development or dataset selection accepted.
Initial objective: MBA 563 Module 8 Field Data Project, with a later optional decision-support extension.

## Business question
Can historical residential housing market characteristics predict ten-year nominal appreciation and help identify geographic markets with relatively strong potential?

Initial scope: US ZIP-code-level (or another approved consistent geographic grain if coverage requires), with an application to Minnesota housing markets. Townhouse-specific estimates are desirable only when supported by actual data; broad market results must be labeled as proxies. No individual-property forecasts in the academic phase.

Target candidate: 100 * (value at t+10 years / value at t - 1), using consistent index/price definitions and exact annual periods. Primary source and final target are subject to D01 feasibility and owner approval.

## Deliverables and roadmap
| ID | Work item | Acceptance criteria | State |
|---|---|---|---|
| G01 | Governance baseline | Owner reviews and accepts rules and charter | Accepted; #1 closed |
| D01 | Dataset feasibility | Compare FHFA, Zillow and Redfin official downloads, coverage, terms, property type and time span; profile actual candidate data where accessible; show at least 500 usable observations and feasible non-leaking chronological holdout, or report blocker | Active; #3; empirical gate blocked |
| D02 | Data preparation | Reproducible Python load, cleaning, exact horizon labels, feature construction, source manifest and quality checks | Planned |
| A01 | Exploratory analysis | Distributions, missingness, market variation, meaningful plots and interpretation | Planned |
| M01 | Modeling and validation | Historical benchmark, linear regression and/or decision tree regression; locked chronological test and error metrics, evidence of no label leakage | Planned |
| R01 | Academic deliverable | Executable notebook with question, source, preparation, EDA, model performance, limitations and business interpretation; confirm full Canvas rubric with owner | Planned |
| F01 | Future enhancement | Separate owner-approved phase: townhouse data, property-level evaluation and ownership/transaction costs | Deferred |

## Validation gates
D01 is a go/no-go gate: verify actual date ranges and geographic coverage, exact ten-year outcomes, sample size after filtering, and sufficient independent temporal test origins. At origin T, training outcome dates must be no later than T; do not use outcomes from later dates even if training feature dates precede T. If ten-year validation is not credible, propose a shorter horizon or descriptive study for approval; do not silently change target. No dataset is selected yet.

Academic minimum: Python, at least 500 rows per Module 5 live-session guidance, a course-approved supervised or unsupervised algorithm, data preparation, EDA, model performance and business interpretation. Full assignment rubric remains to be confirmed.

## Planned repository layout
- AGENTS.md: governance.
- docs/PROJECT.md: charter, roadmap and current checkpoint.
- docs/data/: source manifest and data-quality evidence when approved.
- notebooks/: reproducible academic notebook.
- src/ and tests/: only if needed for reusable logic and validation.
- data/ and outputs/: local-only by default; permitted aggregate publication requires review.

## Decision log
- G01 (accepted; PR #2, merge 7b8bea555124a4d80dfb061ed05a5caccd0bde8f): prioritize academic deliverable before property-level decision support; use public real data and a ten-year market-level research target.
- Open: primary source, exact geographic universe, historical vintages, feature set and feasible split design.
- D01 preliminary evidence: docs/data/D01_FEASIBILITY.md. FHFA ZIP5 is a candidate only; direct workbook download failed in execution environment.
- Next: obtain official workbook privately and profile coverage, label counts and holdout feasibility; no model implementation before source/design approval.
