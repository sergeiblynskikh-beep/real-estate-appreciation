# Project charter and checkpoint

Status: G01 accepted 2026-12-13; governance active; D01 local source profiling and geographic integration completed through notebook Step 12; exact-label and temporal feasibility pending. No analytical development or dataset selection accepted.
Initial objective: MBA 563 Module 8 Field Data Project, with a later optional decision-support extension.

## Business question
Can historical residential housing market characteristics predict ten-year nominal appreciation and help identify geographic markets with relatively strong potential?

Approved D01 feasibility scope: all eligible Minnesota ZIP codes with a 2025 Census ZCTA representative point within 30 straight-line miles of either downtown Minneapolis or downtown St. Paul. Train and forecast across the full eligible local universe (145 HPI-matched ZIPs observed); no three-ZIP restriction. Wider training geography requires owner approval. Townhouse-specific estimates are desirable only when supported by actual data; broad market results must be labeled as proxies. No individual-property forecasts in the academic phase.

Target candidate: 100 * (value at t+10 years / value at t - 1), using consistent index/price definitions and exact annual periods. Primary source and final target are subject to D01 feasibility and owner approval.

## Deliverables and roadmap
| ID | Work item | Acceptance criteria | State |
|---|---|---|---|
| G01 | Governance baseline | Owner reviews and accepts rules and charter | Accepted; #1 closed |
| D01 | Dataset feasibility | Compare FHFA, Zillow and Redfin official downloads, coverage, terms, property type and time span; profile actual candidate data where accessible; show at least 500 usable observations and feasible non-leaking chronological holdout, or report blocker | Active; #3; local coverage verified from owner outputs; label/feature feasibility pending |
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
- 2026-12-13 owner-approved immediate feasibility scope (issue #3): FHFA ZIP5, Census ZCTA Gazetteer, Census ZIP Business Patterns and FRED mortgage rates. Economic sources remain unprofiled; final data and validation design acceptance pending. All eligible local ZIPs retained.
- D01 evidence: docs/data/D01_FEASIBILITY.md. Owner downloaded the workbook and Gazetteer locally and supplied notebook outputs; independent raw-file access remains unavailable.
- Current checkpoint: Steps 1–12 complete based on owner outputs; 145 matched ZIPs, 6,370 ZIP-year records, 6,340 valid positive HPI observations, 1975–2025. No modeling performed.
- NEXT: resume local notebook Step 13 (valid HPI observations), Step 14 (exact ten-year labels), Step 15 (label availability by origin), Step 16 (preliminary chronological counts). Then assess predictor-complete counts and publication timing before requesting D01 acceptance. Preserve all records after 2015 for possible forecasts; only completed labels are used for training. No D02 or model implementation before source/design approval.
- Pending review: PR #4 contains checkpoint reconciliation and proposed WRAP command; no merge until specific updated head approved.
