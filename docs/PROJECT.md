# Project charter and checkpoint

Status: G01, D01 and A01 accepted; D02 accepted with exceptions. M01 owner accepted completed evaluations with negative business validation and no forecasts; exact-head merge pending. R01 next.
Initial objective: MBA 563 Module 8 Field Data Project, with a later optional decision-support extension.

## Business question
Can historical residential housing market trends, geographic characteristics and economic indicators predict medium- and long-term nominal appreciation and help rank eligible residential markets by future growth potential?

Approved D01 feasibility scope: all eligible Minnesota ZIP codes with a 2025 Census ZCTA representative point within 30 straight-line miles of either downtown Minneapolis or downtown St. Paul. Train and forecast across all eligible locations: 155 candidate ZCTAs, 145 FHFA and 149 Zillow ZIPs historically; no shortlist restriction. Wider training geography requires owner approval. Residential property types are broadly in scope where supported by the selected source; Zillow All Homes is not all residential assets and FHFA is a single-family proxy. No individual-property forecasts in the academic phase.

Approved development candidates: Zillow 5-year (primary A/B/C), FHFA 10-year (supporting A/B), FHFA 5-year and Zillow 1-year (comparative A/B/C). Target = 100*(value[t+h]/value[t]-1), exact calendar periods, separate source populations. D01 feasibility and protocol accepted with documented limitations.

## Deliverables and roadmap
| ID | Work item | Acceptance criteria | State |
|---|---|---|---|
| G01 | Governance baseline | Owner reviews and accepts rules and charter | Accepted; #1 closed |
| D01 | Dataset feasibility | Compare FHFA, Zillow and Redfin official downloads, coverage, terms, property type and time span; profile actual candidate data where accessible; show at least 500 usable observations and feasible non-leaking chronological holdout, or report blocker | Accepted; #3 closed; PR #5 verified merge |
| D02 | Data preparation | Reproducible Python load, cleaning, exact horizon labels, feature construction, source manifest and quality checks | Accepted with exceptions; #6 closed; PR #7 verified merge |
| A01 | Exploratory analysis | Distributions, missingness, market variation, meaningful plots and interpretation | Accepted streamlined scope; #8 closed; PR #9 verified merge |
| M01 | Modeling and validation | Historical benchmark, linear regression and/or decision tree regression; locked chronological test and error metrics, evidence of no label leakage | Owner accepted academic modeling; business NO-GO; #10; merge pending |
| R01 | Academic deliverable | Executable notebook with question, source, preparation, EDA, model performance, limitations and business interpretation; review against owner-supplied rubric | Planned |
| F01 | Future enhancement | Separate owner-approved phase: townhouse data, property-level evaluation and ownership/transaction costs | Deferred |

### Proposed research extension

The [post-academic research roadmap](ROADMAP.md) describes E01–E08, beginning with a reproducibility check and an analysis of regional and ZIP-level prediction errors. The roadmap is a proposal. The existing academic scope, validation protocol and M01 findings remain in effect. Research implementation requires separate owner approval.

## Validation gates
D01 is a go/no-go gate: verify actual date ranges and geographic coverage, exact horizon outcomes, sample size after filtering, and sufficient temporal development/test origins (not assumed independent). At origin T, training outcome dates must be no later than T; do not use outcomes from later dates even if training feature dates precede T. Use strict prior-year outcome buffer; do not change approved horizon without review. See docs/data/D01_VALIDATION.md for accepted protocol, narrow temporal coverage and retrospective-vintage limitations.

Academic minimum: Python, at least 500 rows per Module 5 live-session guidance, a course-approved supervised or unsupervised algorithm, data preparation, EDA, model performance and business interpretation. Owner supplied complete 10-point rubric: business problem (3), preparation and algorithm (3), evaluation and suggested 250–500-word summary (4). All code, plots and comments in local Jupyter notebook. See docs/data/A01_ACCEPTANCE.md.

## Planned repository layout
- AGENTS.md: governance.
- docs/PROJECT.md: charter, roadmap and current checkpoint.
- docs/data/: source manifest and data-quality evidence when approved.
- notebooks/: reproducible academic notebook.
- src/ and tests/: only if needed for reusable logic and validation.
- data/ and outputs/: local-only by default; permitted aggregate publication requires review.

## Decision log and checkpoint
- G01 accepted via PR #2, merge 7b8bea555124a4d80dfb061ed05a5caccd0bde8f. WRAP/NEXT and Step 12 checkpoint accepted via PR #4, merge 712f751197bedbc79112d82f624b7c48226069c6; previous pending-review language superseded.
- D01 five approved candidate sources: FHFA, Gazetteer, Zillow ZHVI, FRED, Census ZBP. Redfin documentary comparator only. Owner-approved model priorities above. Evidence through Step 38 in issue #3 and docs/data/D01_SOURCE_MANIFEST.md; earlier docs/data/D01_FEASIBILITY.md is historical checkpoint.
- Latest 2025 complete feature coverage 140 FHFA and 149 Zillow out of 155. All source/horizon sample counts above 500 before temporal split; Zillow 10y has zero matured training at 2015 test and FHFA 10y C has only four origin years; both deferred.
- D01 formally accepted and merged via PR #5, 6ddb3087f7c7be92148bd17f73da39e007aed406; issue #3 closed. Earlier pending status in D01 documents is superseded by acceptance comment.
- D02 owner-run results and waiver in docs/data/D02_ACCEPTANCE.md: 35/35 fingerprint gate, cache parity, regression PASS, 48/52 feature-source checks PASS, 18/18 chronological folds PASS. Geography recalculation and full clean-kernel/local-only confirmation waived, not passed. Preserve limitations and recommend full replay before R01.
- D02 formally accepted with documented exceptions via PR #7, b536a5bd1938d79f146eef41dfa37869fa4606dc; #6 closed. Prior pending status superseded.
- A01 owner-approved acceptance through Step 49: detailed primary Zillow 5y EDA; compact comparative target summaries across 14 folds; detailed comparative EDA deferred. Retain predictors/observations and all validation safeguards. See docs/data/A01_ACCEPTANCE.md.
- A01 formally accepted via PR #9, 01fb56f29c9af1c61e44d93ae85492fcf5463a16; #8 closed. Prior pending status superseded.
- M01 owner acceptance: 262 development and 24 final evaluation rows, locked selections preserved, all four ML candidates negative final R² and no credible geographic ranking. No forecast. Additional diagnostics deferred; see docs/data/M01_ACCEPTANCE.md and issue #10 evidence. Academic acceptance is not deployment validation.
- NEXT: approve exact M01 PR head, verify merge, close #10 and initiate R01 final local notebook review, summary and submission readiness. Preserve all limitations, privacy and validation safeguards.
