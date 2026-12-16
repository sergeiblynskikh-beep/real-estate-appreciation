# E01 — Reproduction and error decomposition

2026-12-16 · [Issue #19](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/19). Base main: `52e62d4757cc86d4595ce453492222f2263f8085`. Proposed acceptance, subject to exact-head owner approval. The [roadmap](../ROADMAP.md) specifies the controlled replay; [M01](M01_ACCEPTANCE.md) remains the historical reference.

**Decision:** recommend accepting E01 as a completed diagnostic and proceeding to E02 design approval. NO-GO for operational predictions, ZIP rankings or individual townhome recommendations. No new source, target, model selection, geography or deployment authorized.

## Execution and evidence

All empirical runs are owner-executed locally; assistant inspected notebook source and owner-reported terminal outputs, not the frozen input bytes or private predictions. Windows 11; Python 3.13.17, NumPy 2.5.2, pandas 3.0.5, SciPy 1.18.1, scikit-learn 1.9.1, openpyxl 3.1.5, ipykernel 7.3.0. Private runner verifies original notebook cell source fingerprints and copies 34 original sources plus one FHFA CSV cache into an isolated temporary directory. It skips cache generation (cell 10), substitutes local archive checks for downloads (81), and prohibits manifest generation (135/141). Other analytical logic and locked models retained; display suppressed. Fresh standalone Python process, with Python network audit guard; physical network disconnection not confirmed. The original notebook was unchanged. The initial path-resolution failure (5/35 resolved) and wrong-working-directory preflight failure were corrected before replay; neither established a hash mismatch.

Private restart commands (from frozen project root, with the original scripts retained under their canonical names):

```sh
python E01_offline_replay.py --root .
python E01_eligibility_audit.py --root . --runner E01_offline_replay.py --run-dir <private-successful-run-directory>
```

Retain the exact executed scripts, notebook, manifests, environment record, run log, reconciliation tables, ledger, decomposition and eligibility outputs privately. The public record contains aggregate evidence only. The eligibility runner rebuilds the panel using 32 original cells, without fitting any models. Synthetic runner checks reported during preparation tested the capture and attrition mechanisms, not predictive performance.

| Gate | Owner-reported result |
|---|---|
| Environment and frozen inputs | 34/34 source files plus 1/1 cache; no duplicate paths or hash mismatches; originals and staged copies verified before and after |
| Geography | 33,791 unique national ZCTAs; Haversine and spherical cosine produce identical 155-key roster; original notebook cells 15/17/20/22 match 155/155; maximum distance discrepancies 2.2e-9 and 6.5e-9 mi, below 0.0001 mi |
| Geography boundary | Zero Minnesota-prefix ZIPs within 0.1 mi of threshold; six distance-eligible ZIPs excluded by prefix 540; prefix is a state proxy |
| Panel regression | FHFA 6,340 x 53; Zillow 3,851 x 51; A/B/C 7/12/26; integrated geography PASS |
| Chronology | 18/18 matched fold audits; strict maturity retained |
| Evaluations | 262 development and 24 final groups; 203/203 published comparisons passed at specified precision; unreported historic metrics lack original reference |
| Prediction ledger | 40,618 records; 286/286 groups reconciled, including counts and metrics; FHFA 10y final matched/native actual and predicted identity PASS |
| Error decomposition | 286/286 identities and RMSE comparisons PASS; max identity residual 4.8928e-11 pp² |
| Eligibility | 61 origin-only rosters; 286/286 exact evaluation-key and actual-value reconciliations; no new fitting |
| Postflight | Original and staged inputs 35/35 each; notebook and manifests unchanged; eligibility audit also preserves ledger and metrics |

The D02 geographical calculation waiver is addressed by this later local audit. Clean-process replay with frozen inputs is evidenced; it is not independent execution or confirmation of physical network isolation. Original D02/M01 records are preserved.

## Error decomposition

For each phase, source, horizon, origin, sample, eligibility configuration, model and configuration, define d = predicted − actual, bias = mean(d), MSE = mean(d²) = bias² + mean((d − bias)²). Centered RMSE is the square root of the last term (population variance). Share = 100 × bias²/MSE when positive. These are descriptive diagnostics, not causal attributions. A realized common shift is unavailable at prediction time and does not improve ranks.

Final matched results (pp except share in percent and Spearman dimensionless; undefined rank denoted —):

| Source/horizon | Method | Actual mean | Predicted mean | Bias | RMSE | Centered RMSE | Bias share | Spearman | Top20 lift |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FHFA 5 | Tree B | 32.161 | 31.116 | -1.045 | 5.753 | 5.657 | 3.297 | — | — |
| FHFA 5 | Mean | 32.161 | 8.013 | -24.147 | 24.801 | 5.657 | 94.797 | — | — |
| FHFA 5 | Persistence | 32.161 | 27.932 | -4.229 | 11.624 | 10.827 | 13.238 | -0.219 | -2.205 |
| FHFA 10 | Mean | 68.757 | 53.523 | -15.235 | 19.732 | 12.540 | 59.612 | — | — |
| FHFA 10 | Persistence | 68.757 | 18.141 | -50.616 | 52.623 | 14.394 | 92.519 | 0.095 | 4.276 |
| FHFA 10 | Linear A | 68.757 | 67.357 | -1.400 | 21.078 | 21.032 | 0.441 | -0.465 | -11.198 |
| Zillow 1 | Tree B | 1.673 | 0.682 | -0.990 | 2.092 | 1.842 | 22.411 | — | — |
| Zillow 1 | Mean | 1.673 | 2.390 | 0.718 | 1.977 | 1.842 | 13.181 | — | — |
| Zillow 1 | Persistence | 1.673 | 4.925 | 3.252 | 3.650 | 1.656 | 79.411 | 0.226 | 0.791 |
| Zillow 5 | Mean | 20.233 | 10.921 | -9.312 | 12.673 | 8.596 | 53.991 | — | — |
| Zillow 5 | Persistence | 20.233 | 35.110 | 14.878 | 20.371 | 13.915 | 53.338 | -0.226 | -0.462 |
| Zillow 5 | Linear B | 20.233 | -0.292 | -20.524 | 22.859 | 10.063 | 80.619 | -0.058 | -0.917 |

The primary final model supports the hypothesis that common bias accounts for most squared error (80.619%). Even perfect retrospective recentering leaves RMSE 10.063 versus 8.596 for the centered historical mean (17.1% higher); rank and lift remain unfavorable. The other three final ML candidates are not bias-dominated. The two final trees are effectively constant and cannot rank.

### Historical matched locked candidates

Equal-origin averages; bias-dominant means share >50%. Mean Spearman excludes undefined values; defined/total explicitly retained.

| Task | Phase | Folds | Bias pp | RMSE pp | Centered RMSE pp | Mean bias share % | Bias-dominant | Mean Spearman | Defined ranks | Positive ranks | Positive lifts |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| FHFA 5 | Dev | 3 | -17.248 | 24.881 | 7.311 | 84.265 | 3 | .107 | 2 | 2 | 1 |
| FHFA 5 | Final | 1 | -1.045 | 5.753 | 5.657 | 3.297 | 0 | — | 0 | 0 | 0 |
| FHFA 10 | Dev | 3 | 41.124 | 43.345 | 10.567 | 81.965 | 3 | .068 | 3 | 2 | 2 |
| FHFA 10 | Final | 1 | -1.400 | 21.078 | 21.032 | .441 | 0 | -.465 | 1 | 0 | 0 |
| Zillow 1 | Dev | 5 | .601 | 3.146 | 2.354 | 25.173 | 1 | .559 | 1 | 1 | 1 |
| Zillow 1 | Final | 1 | -.990 | 2.092 | 1.842 | 22.411 | 0 | — | 0 | 0 | 0 |
| Zillow 5 | Dev | 3 | -10.572 | 16.493 | 7.715 | 69.215 | 2 | .728 | 3 | 3 | 3 |
| Zillow 5 | Final | 1 | -20.524 | 22.859 | 10.063 | 80.619 | 1 | -.058 | 1 | 0 | 0 |

Bias dominated 10/18 matched locked-candidate evaluations; the earlier conversational count of nine was corrected. These are not independent trials.

| Primary origin | Actual mean | Predicted mean | Bias | RMSE | Centered RMSE | Bias share % | Spearman | Lift pp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2012 | 41.968 | 19.664 | -22.305 | 24.418 | 9.937 | 83.440 | .656 | 14.071 |
| 2013 | 34.996 | 20.045 | -14.951 | 16.243 | 6.348 | 84.725 | .790 | 13.861 |
| 2014 | 33.594 | 39.134 | 5.541 | 8.818 | 6.860 | 39.482 | .738 | 13.172 |
| 2020 | 20.233 | -.292 | -20.524 | 22.859 | 10.063 | 80.619 | -.058 | -.917 |

Development ranking succeeded despite large bias; the later ranking failure cannot be fixed by a common shift. FHFA10 centered error nearly doubled. Overlapping windows and the shared final endpoint constrain interpretation. All 286 decompositions are retained privately; aggregate tables above cover locked matched candidates and final matched benchmarks. Plots were requested in the local diagnostic cell but not inspected by assistant.

## Origin-only eligibility

The original scoring mask required finite targets. Freeze features at origin without future-label eligibility, attach exact-year outcomes afterward, and compare ledger keys and observed actuals. This is a retrospective availability audit, not proof of as-of source vintage correctness.

| Final task | Sample | Config | Origin housing rows | Incomplete features | Origin roster | Observed | Missing | Coverage % |
|---|---|---|---:|---:|---:|---:|---:|---:|
| FHFA 5 | Matched | C | 145 | 13 | 132 | 128 | 4 | 96.970 |
| FHFA 5 | Native | B | 145 | 2 | 143 | 139 | 4 | 97.203 |
| FHFA 10 | Matched | B | 144 | 0 | 144 | 140 | 4 | 97.222 |
| FHFA 10 | Native | A | 144 | 0 | 144 | 140 | 4 | 97.222 |
| Zillow 1 | Matched | C | 149 | 0 | 149 | 149 | 0 | 100 |
| Zillow 1 | Native | B | 149 | 0 | 149 | 149 | 0 | 100 |
| Zillow 5 | Matched | C | 149 | 12 | 137 | 137 | 0 | 100 |
| Zillow 5 | Native | B | 149 | 1 | 148 | 148 | 0 | 100 |

Across 61 rosters, 12 have missing labels (24 roster instances, not distinct ZIPs). Development attrition appears only in FHFA5 at origins 2010 and 2014, one missing label in each matched and native A/B/C roster. Minimum observed-label coverage 96.970%. All Zillow final feature-complete ZIPs have labels; attrition cannot explain the primary final ranking failure. FHFA exclusions could affect rank/lift; no predictions for excluded ZIPs were recovered, no missing selected outcomes stress test, no claim of absence of selection bias. Minimum label coverage alone does not satisfy operational coverage or replication gates. At the final five-year origin, C costs 11 eligible ZIPs versus B in each source.

## Disposition and handoff

- E01 analytical checks complete as reported; recommend acceptance of reproducibility and diagnostic findings with stated evidence limits. Exact-head approval required before merge and issue closure.
- Keep the original NO-GO. Negative final ranks and constant outputs preclude practical selection. No causation, independent validation, live-vintage claims or individual-property estimates.
- Next propose E02 using existing FHFA data, A/B/C eligibility and original geography. Preregister five-year target, equal-weight ZIP market, fixed origin-only roster and missing-label policy, maturity/release rules, minimum training years, disjoint windows, paired history controls and simple benchmarks before scoring. Confirm thresholds and scope with owner. Treat examined dates as development evidence. E03 depends on E02.
- F01 townhome data feasibility remains a separate proposed task; the ZIP index study cannot establish a particular townhome's resale appreciation. No data expansion or F01 execution authorized here.
