# E01 — Frozen replay and error decomposition

2026-12-16 · [Issue #19](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/19) · Base main 52e62d4757cc86d4595ce453492222f2263f8085.

## Disposition proposed

GO to consider E02 research; NO-GO for forecasts, ZIP selection or townhome recommendations. E01 reproduces the prior failure and quantifies error components. It does not establish predictive skill. All actual-data execution was performed locally by the owner; the assistant reviewed source and reported aggregates, not raw observations or private run artifacts. E02 requires separate scope approval.

## Design and replay evidence

Follow [roadmap](../ROADMAP.md) E01 and [research protocol](../RESEARCH.md), preserving [M01](M01_ACCEPTANCE.md) settings, exact-year endpoints, feature lists, strict maturity, model locks, matched/native eligibility and tie policy. All prior final outcomes were examined. No source refresh, new predictor, target change or new selection. The original notebook remains unchanged. Source review identified 123 code cells; the standalone runner replaced cache generation (10), download logic (81), and manifest-creation branches (135/141) with read-only verification. Other analytical logic retained. Fresh Python process, isolated staged copies, network guard, interactive displays suppressed. Physical disconnection not independently confirmed. Initial path-resolution and launch-directory failures were corrected before successful execution.

| Check | Owner-reported result |
|---|---|
| Environment | Windows 11; Python 3.13.17; NumPy 2.5.2; pandas 3.0.5; SciPy 1.18.1; scikit-learn 1.9.1; openpyxl 3.1.5; ipykernel 7.3.0 |
| Frozen inputs | 34 source files + one cache; original and staged 35/35 each before and after replay; manifests and notebook unchanged |
| Geography | 33,791 unique national ZCTAs; original and independent 155/155 eligible keys; zero differences; max distance discrepancy 2.2e-9 mi Minneapolis, 6.5e-9 mi St Paul; tolerance 0.0001 mi |
| Boundary | No eligible-prefix ZCTA within 0.1 mi of cutoff; six distance-eligible prefix-540 ZCTAs excluded; state prefix remains proxy |
| Panels | FHFA 6,340; Zillow 3,851; features A/B/C 7/12/26; integrated geography PASS |
| Chronology | 18/18 fold audits PASS |
| Evaluation groups | 262 development + 24 final |
| Prediction ledger | 40,618 private records, 286/286 groups reconciled; FHFA 10y matched/native final identity PASS |
| Published metric parity | 203/203 checks PASS; unpublished historical metrics lack reference |
| Decomposition | 286/286 identities and RMSE comparisons PASS; max identity residual 4.8928e-11 |
| Eligibility | 61 origin-only rosters; all 286 groups reconciled; no additional fits |

Geography and clean-process replay address the previously waived D02 checks within this owner-run verification scope, not independent replication. The actual kernel is standalone Python, not a clean Jupyter execution. The source, original data, manifests, local runners, private logs and row predictions remain private.

## Final matched error decomposition

For error d = predicted minus actual, MSE = mean(d)^2 + mean((d - mean(d))^2). Population variance; bias share = squared bias / MSE. All growth and RMSE figures are percentage points except share and rank. Centered RMSE uses realized bias and is not deployable forecast accuracy. Constant predictions yield undefined ranking metrics.

| Source/horizon | Method | Bias | RMSE | Centered RMSE | Bias share % | Spearman | Top20 lift |
|---|---|---:|---:|---:|---:|---:|---:|
| FHFA 5 | Tree B | -1.045 | 5.753 | 5.657 | 3.297 | undefined | undefined |
| FHFA 5 | Mean | -24.147 | 24.801 | 5.657 | 94.797 | undefined | undefined |
| FHFA 5 | Persistence | -4.229 | 11.624 | 10.827 | 13.238 | -0.219 | -2.205 |
| FHFA 10 | Mean | -15.235 | 19.732 | 12.540 | 59.612 | undefined | undefined |
| FHFA 10 | Persistence | -50.616 | 52.623 | 14.394 | 92.519 | 0.095 | 4.276 |
| FHFA 10 | Linear A | -1.400 | 21.078 | 21.032 | 0.441 | -0.465 | -11.198 |
| Zillow 1 | Tree B | -0.990 | 2.092 | 1.842 | 22.411 | undefined | undefined |
| Zillow 1 | Mean | 0.718 | 1.977 | 1.842 | 13.181 | undefined | undefined |
| Zillow 1 | Persistence | 3.252 | 3.650 | 1.656 | 79.411 | 0.226 | 0.791 |
| Zillow 5 | Mean | -9.312 | 12.673 | 8.596 | 53.991 | undefined | undefined |
| Zillow 5 | Persistence | 14.878 | 20.371 | 13.915 | 53.338 | -0.226 | -0.462 |
| Zillow 5 | Linear B | -20.524 | 22.859 | 10.063 | 80.619 | -0.058 | -0.917 |

Primary final mean actual 20.233%, predicted -0.292%. Common bias dominates primary final squared error but not the other three final ML candidates. Primary centered RMSE remains about 17.1% above centered constant mean. A common shift preserves ordering and cannot repair observed rank or lift.

## Historical locked-candidate diagnostics (matched)

Equal-origin averages, not pooled row statistics. Undefined ranks excluded from mean and counted as nonwins. All development windows and final outcomes previously inspected.

| Task | Phase | Folds | Mean bias | Mean RMSE | Mean centered RMSE | Mean bias share % | Bias dominant folds | Mean rank | Defined rank folds | Positive rank/lift folds |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| FHFA 5 | Dev | 3 | -17.248 | 24.881 | 7.311 | 84.265 | 3 | 0.107 | 2 | 2/1 |
| FHFA 5 | Final | 1 | -1.045 | 5.753 | 5.657 | 3.297 | 0 | undefined | 0 | 0/0 |
| FHFA 10 | Dev | 3 | 41.124 | 43.345 | 10.567 | 81.965 | 3 | 0.068 | 3 | 2/2 |
| FHFA 10 | Final | 1 | -1.400 | 21.078 | 21.032 | 0.441 | 0 | -0.465 | 1 | 0/0 |
| Zillow 1 | Dev | 5 | 0.601 | 3.146 | 2.354 | 25.173 | 1 | 0.559 | 1 | 1/1 |
| Zillow 1 | Final | 1 | -0.990 | 2.092 | 1.842 | 22.411 | 0 | undefined | 0 | 0/0 |
| Zillow 5 | Dev | 3 | -10.572 | 16.493 | 7.715 | 69.215 | 2 | 0.728 | 3 | 3/3 |
| Zillow 5 | Final | 1 | -20.524 | 22.859 | 10.063 | 80.619 | 1 | -0.058 | 1 | 0/0 |

Bias dominates 10/18 matched locked-candidate groups (share >50%). Primary origins 2012/2013/2014/2020 respectively: bias shares 83.440/84.725/39.482/80.619%, ranks .656/.790/.738/-.058, lifts 14.071/13.861/13.172/-.917 pp. Market bias and local ranking are separate problems; no causal attribution. Owner generated primary-origin diagnostic plots via supplied code; images not inspected. All 286 per-origin group diagnostics retained privately, including native results; public summaries focus on locked matched candidates.

## Origin-only eligibility audit

Roster defined by origin housing observation and finite eligibility predictors before attaching future labels. Original score keys reconciled for every evaluation group. No additional model fits. 12/61 rosters missing future labels, 24 missing roster instances (not unique ZIPs), minimum coverage 96.970%. Eight development FHFA5 rosters at origins 2010 and 2014 each missing one label.

| Final task | Sample | Origin housing rows | Feature incomplete | Eligible | Observed | Missing | Coverage % |
|---|---|---:|---:|---:|---:|---:|---:|
| FHFA 5 | Matched C | 145 | 13 | 132 | 128 | 4 | 96.970 |
| FHFA 5 | Native B | 145 | 2 | 143 | 139 | 4 | 97.203 |
| FHFA 10 | Matched B | 144 | 0 | 144 | 140 | 4 | 97.222 |
| FHFA 10 | Native A | 144 | 0 | 144 | 140 | 4 | 97.222 |
| Zillow 1 | Matched C | 149 | 0 | 149 | 149 | 0 | 100 |
| Zillow 1 | Native B | 149 | 0 | 149 | 149 | 0 | 100 |
| Zillow 5 | Matched C | 149 | 12 | 137 | 137 | 0 | 100 |
| Zillow 5 | Native B | 149 | 1 | 148 | 148 | 0 | 100 |

Missing future labels cannot account for primary final Zillow ranking failure; feature selection still restricts coverage. FHFA missingness effect on ranking remains untested; excluded ZIPs were not scored and selected-group coverage/stress tests are future work. Retain original scores for parity. No claim that missingness is random.

## Next decision

Recommend E02 using frozen FHFA and geography, A features before economic joins, exact calendar lags, origin-only rosters, mature training endpoints, paired history-depth controls and simple ranking benchmarks per roadmap. Seek four usable disjoint five-year windows with at least 50 scored ZIPs per window. Confirm five-year equal-weight ZIP target, FHFA property scope, cutoff, benchmarks and proposed gates before scoring. Treat all reviewed outcomes as retrospective, not independent validation. Separate F01 townhome feasibility remains proposed.

Residual limitations: revised historical vintages, unknown release dates, current geography proxy, overlapping windows, shared 2025 endpoint, spatial dependence, incomplete independent replication, no original historical reference for unpublished scores, and no proof of property-level appreciation skill. Public record contains aggregate evidence only. Owner approval of exact PR head required before merge and issue closure.
