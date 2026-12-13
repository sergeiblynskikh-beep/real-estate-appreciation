# D01 — Model design and chronological validation protocol

Status 2026-12-13: owner approved proposed model priorities for development in conversation; protocol proposed for exact-head review. No model fitted, no final performance computed. D01 closure requires explicit merge/acceptance and remaining owner-run local audit. D02 reproducibility and A01 EDA remain separate gates.

## Objective and scope
Rank eligible residential markets by future nominal appreciation, not individual-property resale prices or net returns. Primary Zillow All Homes mid-tier, 5-year cumulative appreciation; supporting FHFA ZIP5, 10-year cumulative appreciation, A/B only; comparative FHFA 5-year and Zillow 1-year A/B/C. Defer Zillow 10-year (zero matured training rows) and FHFA 10-year C (four origin years); other variants out of scope. All 155 eligible Minnesota ZCTAs within 30 straight-line miles of either downtown retained; sources support 149 Zillow/145 FHFA ZIPs historically. No Redfin, forecast series, new source or property-level model authorized. Zillow includes supported SFR/condo/co-op stock, not every residential category; FHFA developmental all-transactions single-family series is a separate proxy.

## Time convention
Origin t denotes housing index year (December for Zillow; annual FHFA measure, not necessarily December). Label = 100*(value[t+h]/value[t]-1), exact calendar joins. Annual features through t only; census reference year t-2 provisionally, no future-reference interpolation. Housing index for t is generally published after period end; illustrative retrospective decision reference is spring t+1 after data publication, not January t. Actual historic decision dates/vintages cannot be reconstructed. Training rows require origin+h < test origin, i.e. completed index outcome by prior calendar year, conservative buffer; label publication still an assumption. For final origin 2025 after all available 2025 housing data, all known labels ending by 2025 can be used only after evaluation/selection is completed. 2025–2030 and 2025–2035 index forecasts are not exact acquisition-to-resale periods.
 
## Pre-registered proposed evaluation
| Task | Development origin candidates | Protected final origin | Final outcome |
|---|---|---|---|
| Zillow 5y | 2012, 2013, 2014 | 2020 | 2025 |
| FHFA 10y | 2000, 2002, 2004 | 2015 | 2025 |
| FHFA 5y | 2010, 2012, 2014 | 2020 | 2025 |
| Zillow 1y | 2014, 2015, 2019, 2020, 2022 | 2024 | 2025 |

Each development fold uses only eligible matured labels at its origin; development test outcomes must finish strictly before the final test origin. Do not use 2015–2020 Zillow 5y development outcome to select a model for origin 2020; it fails the same conservative buffer. Similar rule excludes FHFA 2005–2015 as development for 2015. Require >=2 distinct training origin years and >=1 test row to execute diagnostics; record counts/coverage, flag training samples <500 and small test sets. The >=500 academic guidance is a dataset size criterion, not proof of independent data or a per-fold threshold. Zillow 5y development is extremely narrow (approximately 2–4 matured training origins); use limited fixed candidates instead of extensive tuning. If fewer than two viable development origins or a candidate cannot be compared fairly, simplify or report blocker for approval, never use final test to tune.

Use same train/test ZIP-year keys for comparisons of A/B/C (intersection of complete predictors and finite target per source, horizon, fold). Also report native-coverage A/B and C results separately with explicit denominators. A = 7 housing/geography features; B adds five mortgage indicators; C adds 14 local business indicators. Exclude past_cagr_5y from predictors since deterministic transformation of past_growth_5y; may use it for benchmark. Only explicit allowlists, no future HPI/ZHVI/targets, target-derived features, ZIP identifiers or reference-year helper as features. No mixing target populations. Compare same-source models on same outcomes, cross-source on common keys and separately report target differences.

Benchmarks: matured-training mean; extrapolation of past five-year CAGR to horizon h (100*((1+past_growth_5y/100)**(h/5)-1)). Course-approved candidates: linear regression; decision tree regression fixed max_depth=3, min_samples_leaf=30, random_state=42 (proposed intentionally limited complexity). No tuning against final holdout. Compare mean development fold MAE (equal weight by origin), tie-break by Spearman rank correlation, then simpler model; separately report ranking metrics and benchmark performance. Selection policy fixed before performance inspection. Any alternate target, feature family, hyperparameter search or holdout change needs explicit owner review. Train-only preprocessing if used, no globally fitted transformations. No automatic outlier clipping; EDA on development data, investigate anomalies, document any cleaning rule and apply same rule to test without fitting on test. Prefer interpretable simple model if improvement is not robust. If insufficient development evidence, report descriptive results or fixed-candidate diagnostics rather than declare winner.

Final evaluation once per locked design on final origin; report MAE/RMSE in percentage points, R², Spearman (undefined for constant ranks), top ceil(20% of test ZIPs) realized mean appreciation and difference from same eligible universe mean; deterministic tie-break ZIP ascending and disclose ties (constant benchmark ranking not meaningful). Report per-fold and pooled metrics distinctly, no row-level confidence intervals implying independence. Do not recommend a ranking model solely from lower MAE: require useful ranking performance against the persistence benchmark and disclose weak or inconsistent rank results. Report actual counts and rank stability across origins; no claim of reliable economic gains or significance from correlated nearby ZIPs/overlapping periods. Prior notebook feasibility outputs examined sample labels and descriptive information; final holdout is protected from further fitting/selection, not guaranteed blind. If prior final outcome inspection influenced choices, disclose and treat as exploratory. No forecast until benchmarks and evaluation reviewed; no guarantee or buy/sell recommendation.

## Local audit before acceptance (not yet executed)
Use notebook Step 39 to assert unique keys, target identity, explicit predictor allowlists, exact joins, maturity and development-fold cutoff; compute matched fold counts without reading holdout target values beyond finite availability. Audit economic extremes on development features only, e.g. counts above |100%| for annual growth, inspect original counts/flags for suspect observations without altering raw data. Compare two-year vs three-year ZBP reference lag on matched development eligibility; three-year sensitivity is not a vintage reconstruction. Retain originals, document exact source file hashes and retrieval dates privately; do not commit raw or processed datasets, local paths, credentials or purchase criteria. User must run local notebook checks and share aggregate results. No independent execution of source data. D01 go/no-go review follows; D02 requires reproducible notebook restart/run-all, source manifest, final data quality and leakage tests; A01 and M01 require subsequent approval gates.


## Step 39.1–39.4 — Owner-run audit evidence (2026-12-13)
Reported by owner from local notebook; not independently rerun. FHFA and Zillow integrity/target alignment PASS; three predictor allowlists PASS. All 14 proposed matched development folds meet the preliminary >=2 training origin years and nonzero test rows rule.

| Source / horizon | Development origin | Training rows | Training origin years | Test rows |
|---|---:|---:|---:|---:|
| Zillow 5 | 2012 | 285 | 2 | 141 |
| Zillow 5 | 2013 | 427 | 3 | 142 |
| Zillow 5 | 2014 | 568 | 4 | 141 |
| FHFA 10 | 2000 | 645 | 10 | 140 |
| FHFA 10 | 2002 | 849 | 12 | 140 |
| FHFA 10 | 2004 | 1073 | 14 | 142 |
| FHFA 5 | 2010 | 547 | 4 | 135 |
| FHFA 5 | 2012 | 823 | 6 | 138 |
| FHFA 5 | 2014 | 1102 | 8 | 137 |
| Zillow 1 | 2014 | 1126 | 8 | 141 |
| Zillow 1 | 2015 | 1268 | 9 | 138 |
| Zillow 1 | 2019 | 1819 | 13 | 136 |
| Zillow 1 | 2020 | 1955 | 14 | 137 |
| Zillow 1 | 2022 | 2228 | 16 | 148 |

Zillow 5y first two folds below 500 training rows; later fold 568. The 500-row criterion applies to the overall academic dataset, not proof of per-fold adequacy. Two to four training origin years and overlapping development labels warrant fixed low-complexity candidates and cautious interpretation; no extensive tuning or claim of independent market cycles.

Outlier screening before 2020: annual employment growth >100% in 7/3466 values; 3-year in 32/3141; 5-year in 72/2844. Annual employment maximum 1006.19%, 5-year maximum 1491.18%; five-year establishment maximum 1110%. Counts are feature-observations, not unique records. No deletion, clipping or causal explanation established. Underlying numerator/denominator/flags inspection pending; use fold-specific training-only EDA before modeling. Screening through 2019 does not constitute training-only EDA for earlier folds or the FHFA 10y holdout; do not reuse those aggregate distributions for model selection.

| Source | ZBP lag | Usable 5y rows | Train at 2020 | Test at 2020 | 2025 forecastable ZIPs |
|---|---:|---:|---:|---:|---:|
| FHFA | 2 | 2704 | 1922 | 128 | 140 |
| FHFA | 3 | 2575 | 1789 | 127 | 140 |
| Zillow | 2 | 2229 | 1410 | 137 | 149 |
| Zillow | 3 | 2236 | 1413 | 136 | 149 |

Lag sensitivity measures eligibility only, not prediction accuracy; two-year lag remains provisional, three-year robustness candidate. Actual historic releases not exhaustively verified. No holdout performance measured.

Remaining D01 work: Step 39.5 private source fingerprint and local notebook checkpoint, Step 39.6 inspect extreme annual economic growth inputs and flags using primary-model development-eligible historical features only, report aggregate dispositions; explicitly defer fold-specific treatment decisions to A01. Verify local artifact availability and document any missing source evidence. D02 run-all reproducibility and full feature audit remain separate gates. No training or merge authorized by these results.


## Step 39.5–39.6 — Final preliminary audit disposition (2026-12-13)
Owner provided a 34-row local file inventory: 34/34 available, nonzero sizes and displayed SHA-256 fingerprints (truncated in shared display). Four source files plus 30 annual ZBP archives. Full digests remain local; exact retrieval timestamps, authenticity, CSV cache parity, and clean-kernel notebook reproduction are not independently established. Save the notebook and preserve its source inventory locally; D02 must verify these matters and reproducible execution.

The bounded annual-employment anomaly screen (reference year + 2 <= 2008 and growth >100%) returned four rows. Recomputed growth from reported previous/current employment counts is consistent to rounding: 255.36%, 128.95%, 109.18%, 107.90%. Three prior counts below 250; one prior count 2,341. All four reported current-year legacy and noise flags blank. Two ZIPs have no housing coverage in either source; they cannot directly enter either current housing model. The other two require fold-specific eligibility checks. No prior-year disclosure flag verification or external corroboration of actual business events. Screen is a bounded source inspection, not proof that all extreme values are valid or training-eligible. Retain original values; no automatic clipping/deletion. A01 will inspect wider extremes, reporting breaks and train-only treatment per fold; no protected outcomes used for these decisions.

D01 disposition: recommend conditional feasibility acceptance (GO for D02 reproducible preparation, not model validation or deployment). All required candidate data and preliminary chronological folds exist. Remaining limitations accepted only as research constraints: incomplete historical release verification, revised vintages, 2025 geography, overlapping periods/spatial dependence, narrow Zillow 5y development depth, unverified full local digests/cache parity/run-all and further outlier investigation. No model fit, protected holdout score or forecast. Final acceptance requires owner approval of verified PR head; issue stays open until merged and verified.
