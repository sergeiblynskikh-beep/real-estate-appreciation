# Twin Cities home appreciation • independent review and research roadmap

**15 December 2026**  |  [Accepted repository snapshot](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/commit/89e478d228c27a68f22cd69bc955ecc4ad2a5876)  |  Evidence includes the executed local notebook

## 1. Executive recommendation

**Keep the current model out of use. Start a five-year ZIP ranking study using the existing FHFA history.** Predict how many percentage points each ZIP will gain or lose relative to the other eligible Twin Cities ZIPs. Test whether the best fifth consistently beats the market and simple rules. Estimate the region's absolute appreciation separately only if there is a use for that forecast.

The strongest immediate opportunity is in the existing data. At the 2020 origin, requiring the full economic feature set left 14 training years for FHFA five-year growth. The housing and geography specification retained 35. Run the same method on the same test ZIPs while changing only the available training history. That will tell you whether a longer record helps before you invest in new sources.

The Zillow result poses two separate problems. Its historical mean benchmark beat the fitted model by **10.246 percentage points** of mean absolute error (MAE). Even a perfect correction to the common market level would leave the same 28 ZIPs at the top. They underperformed by 0.917 points. The first question worth paying to answer is whether a repeatable local signal exists.

## 2. Current project assessment

I reviewed [governance](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/blob/89e478d228c27a68f22cd69bc955ecc4ad2a5876/AGENTS.md), the [charter](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/blob/89e478d228c27a68f22cd69bc955ecc4ad2a5876/docs/PROJECT.md), [source manifest](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/blob/89e478d228c27a68f22cd69bc955ecc4ad2a5876/docs/data/D01_SOURCE_MANIFEST.md), [validation protocol](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/blob/89e478d228c27a68f22cd69bc955ecc4ad2a5876/docs/data/D01_VALIDATION.md), [D02](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/blob/89e478d228c27a68f22cd69bc955ecc4ad2a5876/docs/data/D02_ACCEPTANCE.md), [A01](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/blob/89e478d228c27a68f22cd69bc955ecc4ad2a5876/docs/data/A01_ACCEPTANCE.md) and [M01](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/blob/89e478d228c27a68f22cd69bc955ecc4ad2a5876/docs/data/M01_ACCEPTANCE.md). The main branch includes PR #11 despite pending-merge wording. R01 covers academic completion. Keep the research extension separate.

**Verified against the saved notebook.** I checked target joins, feature lists, maturity filters, model construction, scoring and saved tables. I recomputed the primary development averages from the three displayed fold rows. In a small synthetic test, the notebook scorer handled constant predictions, a cutoff tie and a common shift as intended. I did not rerun the source pipeline or refit the models.

| Matched evaluation | MAE, pp | R² | Spearman | Top fifth minus market, pp |
|---|---:|---:|---:|---:|
| Zillow 5y linear B, development | 14.791 | −1.128 | 0.728 | +13.701 |
| Zillow 5y linear B, 2020–25 | 21.685 | −6.071 | −0.058 | −0.917 |
| Zillow 5y historical mean, 2020–25 | 11.439 | −1.173 | Undefined | Undefined |
| FHFA 5y tree B, 2020–25 | 4.193 | −0.034 | Undefined | Undefined |
| FHFA 10y linear A, 2015–25 | 16.563 | −1.825 | −0.465 | −11.198 |
| Zillow 1y tree B, 2024–25 | 1.593 | −0.289 | Undefined | Undefined |

The two final trees were effectively constant. Zillow’s one-year tree also produced a defined rank in just one of five development folds. The FHFA five-year tree was diagnostic. The historical mean won that task's development selection. R² compares squared error with using the realized test mean. The historical mean is a separate, feasible forecast. All four final machine learning results were negative on R² and all end in 2025.

**Retain** exact calendar joins, explicit predictor lists, strict label maturity, common-sample and native comparisons, the fixed geographic definition and reporting of undefined ranks. D02 records 35/35 fingerprint checks, 48/52 feature checks and 18/18 chronological audits. Clean offline replay and four geography checks were waived. The saved outputs document execution, while the original source bytes remain unverified here.

**Replace** MAE-first selection for ranking, mandatory completeness on unused predictors and one endpoint as evidence of generalization. Archive the academic comparison intact. Stop tuning the old holdout.

## 3. Priority methodological findings

1. **Too few market episodes.** Zillow development used 285, 427 and 568 rows from only 2, 3 and 4 years. In the last training sample 91.73% of outcomes were negative. The 2012–17, 2013–18 and 2014–19 tests share the 2014–17 interval. Repeated recovery behavior could look like three successes. Test the longer FHFA panel over distinct windows and remove each window in turn.
2. **Market movement obscures local information.** A01 reports pooled Spearman of −0.568 for past five-year growth and just +0.013 averaged within years. The saved final scatter shows forecasts clustered around zero despite realized average growth of 20.233%. Decompose level error from within-market error, then fit the latter directly. A common shift alone cannot fix ranking.
3. **Sample choice changes the experiment.** FHFA five-year training fell from 3,986 to 1,922 rows under full matching. The native and matched primary Zillow failures were similar, so filtering alone is an unlikely cure. Separate lost years, lost ZIPs and incremental feature information using fixed test keys.
4. **The models had unstable or weak inputs.** Five national mortgage variables supply at most three centered directions over four training years and no within-year differences. Three- and five-year housing growth correlated at 0.980. Compare regularized and unregularized local fits. Put rates in the market component. Test resident resources separately from workplace payroll.
5. **Chronological splits still use revised history.** [FHFA](https://www.fhfa.gov/faqs/hpi) revises prior estimates. Its [ZIP research panel](https://www.fhfa.gov/research/papers/wp1601) was introduced in 2016. [Zillow](https://www.zillow.com/research/zhvi-methodology/) upgraded its full series in 2023. Test extra lags and archive releases prospectively. Earlier backtests measure retrospective signal.
6. **Nearby ZIPs share shocks.** One metro cannot show whether relationships transfer. Remove contiguous subregions, then test other metros on the same dates. Extra ZIPs add local variation without adding national cycles.
7. **Execution and eligibility need tightening.** The notebook writes its CSV cache before checking fingerprints, can download missing archives and contains out-of-order execution counters. It also requires a known future label before selecting test rows. I found no obvious forward-target join error. Verify replay and freeze the forecast roster before attaching outcomes to measure attrition.

## 4. Recommended analytical architecture

**Target.** For a positive index value V at annual origin t, use cumulative nominal growth g = 100 × (V[t+5]/V[t] − 1). Within each source, market and origin, let M be the equal-weight average of g over the observable outcomes of the frozen eligible roster. Fit e = g − M in percentage points. Treat incomplete rosters as partial observations and stress-test missing outcomes. This benchmark represents the average eligible ZIP. Each ZIP carries equal weight regardless of housing stock. Realized M is for mature labels and evaluation only.

Rank predicted e. Equal weighting answers which ZIP outperforms its local alternatives. A national comparison answers a different geographic question. Annualizing growth preserves order for the same horizon and positive endpoints. Report it secondarily. A one-year test can diagnose faster signals, but cannot establish five-year value. Defer ten-year forecasts and probabilities until there are enough distinct outcomes to assess calibration.

**Models.** Start with weighted least squares as the control and ridge regression as the preferred estimator. A third approach, a partially pooled model with metro-specific slopes, is conditional on evidence of transfer with stable differences across markets. Defer boosting and spatial autoregression. First check whether simple scores survive region and time exclusions. Never use neighbors' future realized returns as predictors.

**Two components.** Fit a regional forecast once per market-year, and a local excess model on ZIP-years. Add the two forecasts only for absolute growth. This avoids counting the same national rate observation hundreds of times. It also prevents a useful regional forecast from being mistaken for ZIP selection skill. Test the combined model against a direct forecast using identical rows.

**Geography.** Keep the 155 Minnesota candidate ZCTAs within 30 miles of either downtown as the decision universe. Start locally. Next test a small, fixed Midwest panel using the national FHFA workbook. Statewide pooling mixes rural and urban markets. Broader comparable US metros are a replication option after transfer works. Nationwide pooling is premature.

**New data in priority order.** Use the existing housing, business and rate sources first. A new source must add information on paired dates without silently shortening the primary panel.

| Official source and grain | Coverage and publication evidence | First test |
|---|---|---|
| [IRS SOI Individual Income Tax Statistics, ZIP Code Data](https://www.irs.gov/statistics/soi-tax-stats-individual-income-tax-statistics-zip-code-data-soi), ZIP/tax year | 1998, 2001, 2004–23. [IRS release notices](https://www.irs.gov/statistics/soi-tax-stats-whats-new) show 2022 in February 2025 and 2023 in October 2026, about 26–34 months after year-end. | Relative wages per return and change in return counts. Treat filing composition as a risk. Counts are a weak household proxy. |
| [Census ACS five-year detailed tables](https://www.census.gov/data/developers/data-sets/acs-5year.html), ZCTA/rolling period | [First ZCTA period](https://www.census.gov/programs-surveys/acs/news/data-releases.2011.html) 2007–11, through 2020–24 verified. Roughly 12–13 months after end, [latest checked release](https://www.census.gov/programs-surveys/acs/news/updates.2026.html) January 29, 2026. | ZHVI divided by household income or annual gross rent. Use dollar-valued ZHVI only. Check margins of error, housing units and population over non-overlapping periods. |
| [Realtor.com Economic Research Monthly Housing Inventory](https://www.realtor.com/research/data/), ZIP/month | [Series history](https://www.realtor.com/research/october-2026-data/) from July 2016. November 2026 updated December 7. Verify ZIP starts, flags and revisions. | Active listings, days on market and new listings for a separate one-year liquidity test. |

With strict s + 5 < T, a July 2016 series cannot supply even one mature five-year training origin for T = 2020. ACS has limited runway too. Defer direct migration, construction permits and finer employment series until geography mapping and release histories justify them. Housing-unit growth measures net supply change and cannot identify construction separately.

## 5. Prioritized implementation roadmap

Treat each item as a proposed bounded issue. Obtain owner approval for the post-course scope, methodology and each expansion. Use a branch and PR with the issue ID, checks, limitations, actual results and next action. Keep raw extracts, private outputs, paths and household information out of the public repository. Verify the diff and obtain approval for the specific commit before merging. A negative result can complete an issue.

### E01 • Reproduce and explain the failure

**Objective** — Reproduce the saved results.

**Hypothesis** — Common market bias accounts for most squared error.

**Rationale** — A reproducibility defect would undermine every subsequent comparison.

**Inputs** — Frozen D02 files, manifests, local notebook and M01.

**Actions** — Replay offline, recalculate geography and recover per-origin errors. Use the procedure in §6.

**Deliverables** — Private replay and prediction ledger, aggregate reconciliation, level-versus-local error table and exception log.

**Acceptance criteria** — Match all 155 geography keys, 18 fold audits, 262 development and 24 final evaluation rows. Reconcile published metrics to display precision. Check the error identity for every group.

**Decision gate** — Resolve material mismatches before comparative claims. If old inputs are lost, declare a separate vintage and reproduce the design under a new baseline. Preserve the old result.

**Dependencies** — owner-approved extension and private inputs. **Effort** — medium. **Priority** — essential.

### E02 • Recover historical depth and test simple rules

**Objective** — Measure what earlier observations contribute.

**Hypothesis** — Longer history improves five-year screening.

**Rationale** — The largest immediate loss of usable history is avoidable.

**Inputs** — E01, FHFA ZIP5, geography and existing A/C eligibility flags.

**Actions** — Build the annual calendar, freeze rosters, calculate matched controls and compare simple ranking rules.

**Deliverables** — Local panel, coverage waterfall, origin calendar, benchmark scorecard and a plot of lift over time.

**Acceptance criteria** — Unique keys, no future inputs, all excluded origins explained, and results for every viable origin including failures. Seek four disjoint five-year intervals with at least 50 scored ZIPs each.

**Decision gate** — If depth falls short, report exploratory evidence only and check peer feasibility before fitting more models. If a simple rule is competitive, retain it as the incumbent.

**Dependencies** — E01 or documented replacement baseline. **Effort** — medium. **Priority** — essential.

### E03 • Isolate local ranking skill

**Objective** — Separate local ranking from regional forecasting.

**Hypothesis** — A within-market fit beats raw regression and the best rule.

**Rationale** — Removing market variation during estimation may change slopes and ranking.

**Inputs** — E02 folds, features and benchmark scores.

**Actions** — Apply the controlled comparisons in §6. Check stability across time and geography.

**Deliverables** — Paired score differences, coefficients, region exclusions, error decomposition and a recommendation to keep the model, keep a rule or stop.

**Acceptance criteria** — All candidate comparisons share keys and weights. Verify the shift invariant, maturity, fold-local preprocessing and constant-score handling. Report every attempted comparison.

**Decision gate** — Advance a stable winner to E04. If neither the rules nor the model shows positive average lift and rank, allow at most one preregistered peer test. Stop if that also fails.

**Dependencies** — E02. **Effort** — medium. **Priority** — essential.

### E04 • Check whether both price measures tell the same story

**Objective** — Measure agreement across price indices.

**Hypothesis** — A useful FHFA ranking carries over to Zillow.

**Rationale** — The original matched market means differed, 32.161% versus 20.233%, with different ZIP coverage and measurement periods.

**Inputs** — Common ZIPs and origins with exact endpoints.

**Actions** — First compare realized growth rank correlations, differences and top-fifth overlap. Then score the frozen FHFA ordering against each outcome on the same roster. Only after that, refit separately on Zillow where history permits. Label thin folds.

**Deliverables** — Paired source table, overlap plot and source-specific limitations.

**Acceptance criteria** — Identical scored keys for paired results. Report both native universes separately, count usable windows and disclose annual versus December timing.

**Decision gate** — If the signal reverses or overlap is too short, restrict conclusions to the supported index. Do not average conflicting labels.

**Dependencies** — E03 and approved Zillow use. **Effort** — low. **Priority** — recommended for research, essential for broader housing claims.

### E05 • Test geographic transfer

**Objective** — Test peer-market training on fixed dates.

**Hypothesis** — Pooling improves Twin Cities ranking.

**Rationale** — Other metros can vary in local supply and demand during the same national cycle.

**Inputs** — Existing national FHFA and Gazetteer files.

**Actions** — Preselect illustrative peers such as Milwaukee, Madison, Des Moines and Omaha by region and data availability. Reserve two others, such as Indianapolis and Columbus, before viewing outcomes. Freeze downtown anchors, 30-mile rules and overlapping-ZIP assignment. Use a common nearest-center distance in all arms. Compare local-only, peers-only and pooled fits on identical Twin Cities dates with equal market weights within year. Omit each donor once.

**Deliverables** — Frozen geography manifest, transfer matrix and target-market deltas.

**Acceptance criteria** — No duplicate ZIP assignments, no reserved labels in training or selection. Show how much each donor changes results.

**Decision gate** — Prefer pooling only for positive rank and lift increments that persist after donor removal. Otherwise retain the local incumbent. If local and peer experiments both failed, close the ranking track.

**Dependencies** — E02, E03 and geographic approval. **Effort** — high. **Priority** — recommended.

### E06 • Add one economically motivated signal at a time

**Objective** — Measure incremental value at fixed coverage.

**Hypothesis** — Local resource growth adds information beyond price history.

**Rationale** — Selecting all available predictors together confounds information with coverage loss.

**Inputs** — Frozen incumbent and timing-approved features.

**Actions** — First test existing ZBP employment growth at two- and three-year lags. Next test IRS wages per return, then count growth, subject to timing. Keep ACS affordability and listing liquidity in short-history studies. For each addition compare full baseline, baseline restricted to new coverage and augmented model on that identical restricted sample.

**Deliverables** — Source manifest, as-of join tests, attrition and incremental performance table.

**Acceptance criteria** — Record units, suppression, geography, release evidence, vintage and rights. Require positive paired changes in rank and lift surviving window deletion. Insufficient eligible windows cannot establish value.

**Decision gate** — Keep a family only if its gain survives the restricted comparison and coverage gate. Stop after two failed additions. Do not shorten the main series to accommodate recent data.

**Dependencies** — E03 survivor, source approvals. **Effort** — medium per family. **Priority** — optional.

### E07 • Test absolute accuracy and uncertainty

**Objective** — Validate absolute forecasts separately.

**Hypothesis** — An independent regional component improves accuracy.

**Rationale** — A ranking can remain useful while absolute growth is unreliable.

**Inputs** — E02 panel, rates and optional local scores.

**Actions** — Collapse to one M per market-origin. Compare zero growth, mature historical mean and median, trailing five-year growth and a ridge model with trailing regional growth and mortgage-rate change. Test the market alone, market plus frozen local score and a direct ZIP fit. Calibrate 80% intervals from previously matured out-of-sample residuals of the full forecast. Track mean interval width, coverage and rank stability by block. With too few residual blocks, report uncertainty as unresolved.

**Deliverables** — Regional and ZIP error tables, interval reliability plot and separate usage decisions.

**Acceptance criteria** — No realized future M at prediction time. All arms use identical test keys. Evaluate MAE, RMSE, bias, R² and intervals against a comparably calibrated benchmark.

**Decision gate** — Withhold absolute forecasts if §7 fails. A regional-only result cannot authorize ZIP selection.

**Dependencies** — E02 and a frozen local candidate for the combined arm. **Effort** — medium. **Priority** — essential for absolute forecasts.

### E08 • Seek independent evidence and freeze a decision

**Objective** — Replicate beyond the design sample.

**Hypothesis** — The locked procedure retains skill in new places and periods.

**Rationale** — Historical redesign consumes the old holdout.

**Inputs** — Locked candidate, reserved metros and archived releases.

**Actions** — Lock the model, data dates, eligibility, benchmarks, update policy and thresholds. Score the two reserved metros once under the locked transfer protocol. Separately save dated, private Twin Cities research predictions with input hashes before outcomes exist. Define first-release scoring and later revision sensitivity. Any post-test change creates a new version.

**Deliverables** — Dated protocol, private score ledger, replication results and signed-off scope of use.

**Acceptance criteria** — Independent geography and prospective time evidence are labeled separately. Report every miss, missing endpoint and revision. No retroactive replacement of predictions.

**Decision gate** — Apply §7. Keep promising but unconfirmed results in research. If a locked attempt fails, retire it before suggesting a new hypothesis.

**Dependencies** — locked survivor and owner authorization. **Effort** — low setup, multi-year observation. **Priority** — essential before reliance.

## 6. Implementation instructions for the first three experiments

### E01 • Freeze, replay, diagnose

1. Work in a private copy. Record Python, OS, NumPy, pandas, SciPy and scikit-learn versions. The notebook records Python 3.13.17 on Windows. Hash inputs using `hashlib.sha256` and compare with both pre-existing JSON manifests **before** running cells. Require 34 originals plus the cache. Fail on missing files. Disable downloads, cache overwrites and manifest creation in the replay copy. Preserve the original unchanged.
2. Use a clean kernel with network access disabled. Recompute the two great-circle distances using the spherical cosine formula with the cosine clipped to [−1,1], radius 3,958.76 miles and the notebook's two anchor coordinates. Compare against Haversine to 0.0001 mile and verify boundary membership and five-character ZIPs. Use 44.9778, −93.2650 and 44.9490, −93.0930. Preserve the original prefix rule for parity, then flag questionable state assignments separately.
3. Recreate unique source–ZIP–year keys. Use one-to-one merges with shifted years for all endpoints. Assert exact year differences, finite positive values and no training keys in validation. Check 6,340 FHFA and 3,851 Zillow rows and the 7/12/26 feature lists. Match primary training years 2/3/4 and row counts 285/427/568. Confirm 1,410/137 and 1,470/148 final matched/native rows. Compare metrics to the saved precision, with tolerance 0.00051 for three-decimal values and identical undefined flags.
4. Capture one private row per source, horizon, sample, model, configuration, origin and ZIP. Include actual, predicted, eligibility and latest training endpoint. Compare older sample selection with an origin-only roster, reporting missing future labels separately. Preserve existing scores for parity.
5. Let d = prediction − actual. With `groupby` on every key except ZIP, compute mean(d), mean(d²), mean(d)² and mean((d−mean(d))²). Use population variance, ddof=0. The last two terms must sum to MSE within floating-point tolerance. Show bias share when MSE is positive. Plot predicted versus actual by origin and chart bias versus centered error. Never subtract the realized error in a deployable forecast.

**Owner evidence** — Provide a replay log, key and metric differences, and the decomposition. Suggested files are `tests/test_replay.py` and `docs/data/E01_REPLAY.md` with a private notebook appendix. If centered errors remain large or ranks fail, improving the market level alone has limited value. If reproducibility fails, isolate code, data and package differences before continuing.

### E02 • Build the history and benchmark experiment

1. A is the seven-variable housing and geography set. B adds five mortgage variables. C adds fourteen workplace features to B. In `src/panel.py`, start from valid FHFA rows, before the economic join. Use one row per source–market–ZIP–origin with value, lag values, A inputs, known-at date, roster flag, exclusion reason, endpoint year, label availability, g, M and e. Keep targets in a separate table until the roster and scores are frozen. Use five-digit strings and `merge(validate='one_to_one')`. Never substitute the previous observed row for an exact annual lag.
2. Use June 30 of T+1 as a proposed reporting cutoff for index year T. Restrict features to reference dates through T and releases available by cutoff. Where vintages are unknown, mark retrospective rows and run an extra-year lag sensitivity. Require s+5 < T and a released training label by cutoff. For T=2020 the latest training origin is 2014 and its endpoint is 2019. A 2015 origin fails the rule.
3. Reuse growth over one, three and five years, sample SD and positive count of the five annual returns, plus the two distances. Freeze A eligibility without examining future values. Keep missing-history cases out of this specification. For optional features first use paired complete cases, then test training-only median imputation with missing indicators for ordinary gaps. Never impute outcomes, concealed values or pre-source years.
4. In `src/backtest.py`, enumerate every T through 2020 with at least ten distinct mature training years and 50 forecastable ZIPs. Record attempted and excluded origins. Score on available outcomes, report exclusions, and show the fixed sequence 1995, 2000, 2005, 2010, 2015, 2020 where viable. Report all four alternative five-year offsets together. Adjacent windows share boundary levels and spatial shocks can persist.
5. Use identical A test keys and a fixed weighted linear A control. Compare training on C-complete rows, all A rows in C-supported years, then all A years. The first difference measures restored rows, the second restored years. Hold the label benchmark M fixed across arms. Show all-history-only folds separately. Never require C on the main test. Use the same ten-year floor for each paired arm. Because C supports few paired dates, repeat the all-A control on the latest ten mature years versus all mature years at every feasible origin.
6. For absolute growth use zero, equal-year matured historical mean and median, and trailing five-year growth. For ranking use one- and five-year trailing growth minus the same-date peer mean, their negatives, and the ZIP's past mature excess sum divided by n+5, with n available labels and zero for no history. This is a fixed shrinkage heuristic. Zero excess is the no-skill lift reference. It cannot rank.
7. Fix k = ceil(0.2 × roster size). Freeze selection before scoring. Use fractional weights across ties at the boundary and report tie mass. Compute Spearman with average ranks and lift as selected realized growth minus roster mean. Do not replace missing selected outcomes. Report observable-subset results, coverage of selected and full rosters and a stress case assigning missing selected outcomes the training 10th percentile and other missing outcomes the 90th. Flag sensitivity. Constant scores receive undefined ranks and count as failures for consistency.

**Owner evidence** — Supply the calendar, coverage waterfall, three-arm paired comparison and per-origin benchmark plot in `docs/data/E02_BENCHMARKS.md`. Include tests for skipped years, missing endpoints, ties and the maturity boundary. Fewer than four usable disjoint windows limits the experiment to exploration.

### E03 • Test the incremental value of local modeling

1. Freeze E02 before opening model scores. Implement `src/local_models.py` with the same A features and keys in three arms. Fit raw g on raw X with an intercept, excess e on within-roster centered X without an intercept, then the same centered fit with ridge. The first two use least squares. The third changes only the penalty. Use all A history. Never select features using later results.
2. Compute X* = X − mean(X) within the market and origin using only observable roster inputs, before joining future outcomes. This assumes simultaneous scoring of the whole roster. Fit scales on training rows only. Use weight 1/n per row within an origin of n labeled training ZIPs and normalize total training weight to one. For peers, divide each year's mass equally by market, then by ZIP. Use `StandardScaler(with_mean=False)` with training weights on centered features and `Ridge(alpha=0.1, fit_intercept=False)` with the same normalized weights. This is one fixed trial. Do not search penalties.
3. For local error comparisons subtract the contemporaneous mean **prediction** from each arm's scores. Verify that shifting predictions by a constant leaves order and lift identical. Check that shifting all outcomes within one market-year leaves e unchanged. Test that changing future targets cannot change earlier predictions, membership or scaling.
4. Produce one row per candidate and origin with rank, lift, centered MAE/RMSE, coverage, tie count and deltas against every fixed rule. Average dates equally. Compare with the strongest fixed rule over the entire evaluation as a hurdle. For a feasible changing incumbent select using only prior matured inner folds. Never choose a different ex-post winner each year.
5. Plot coefficient paths and paired lift by origin. Split geography using the two fixed median coordinate lines of the candidate universe. Refit excluding each quadrant's training history and report performance on the omitted area where size permits, plus a separate sensitivity dropping each quadrant from scoring. Remove each disjoint window in turn. Report time-block ranges with full ZIP panels intact. Do not calculate confidence from independent ZIP rows.

**Owner evidence** — Submit `tests/test_local_models.py`, `docs/data/E03_SIGNAL.md`, the frozen specification and all attempted results. If centering helps but ridge adds little, keep the simpler fit. If a fixed rule wins, validate that rule. If apparent value relies on one period, one area or unresolved attrition, withhold promotion.

## 7. Success criteria and decision gates

These are proposed screening thresholds for five-year cumulative percentage points. They express an initial tolerance for weak evidence and complexity. They have no established financial value. Agree on them before scoring.

| Dimension | Proposed GO requirement |
|---|---|
| Ranking | Equal-origin mean Spearman ≥0.20, average lift ≥2 pp, positive lift in ≥70% of scheduled viable origins. At least 90% of origins must yield defined ranks. Count undefined ranks as non-wins and show their frequency. |
| Incremental value | To prefer a fitted model, require ≥1 pp extra average lift over the strongest fixed ranking rule and no reduction in mean Spearman. A rule itself may qualify against no skill if it clears the other tests. |
| Absolute accuracy | ≥10% lower equal-origin MAE than the best fixed absolute benchmark on paired rows, no worse RMSE and positive MAE skill in ≥70% of origins. Report signed bias and R². |
| Stability | At least four usable disjoint five-year windows. Positive average relevant skill after deleting each window. Report rising/falling rate conditions defined by the prior one-year rate change and positive/negative realized market growth for diagnosis only. Require positive average skill in both rate groups, at least two observations each. An unobserved downturn remains unvalidated. |
| Uncertainty | For ranking, report dispersion of selection frequency and lift across blocks. Require a positive lower 90% block-based bound on lift for reliance. For absolute use, nominal 80% intervals should cover 75–85% with width no greater than the calibrated benchmark. Few blocks leave uncertainty unresolved. |
| Coverage and replication | Score ≥85% of 155 candidates (132) in each intended-use origin, observe ≥95% of frozen roster and top-group outcomes in validation, and retain direction under missingness stress. Require independent geographic replication for transfer claims and genuinely prospective local evidence before operational use. |

**GO** applies only to the specific output passing its gates. Report ranking and absolute decisions separately. Use a moving-block resample of at least five consecutive origins keeping all ZIPs together, check longer blocks and show leave-one-window-out ranges. Four blocks are a feasibility floor. Do not present a fragile interval as proof.

**CONDITIONAL GO** permits further research or private shadow evaluation if results are positive but coverage, cycle diversity, interval reliability or independent testing is insufficient. If a simple rule matches the model, advance the rule alone.

**NO-GO** applies to the failed output if leakage is unresolved, rank or lift is nonpositive, skill disappears under the planned checks, or absolute errors do not beat simple forecasts. An honest negative result closes that branch. The current models remain NO-GO.

## 8. Required additional inputs from the owner

Approve the post-academic scope and E01 first. Make the original files, cache and manifests available in the private execution environment, or retain them locally for replay. Before E02, confirm five years, the equal-weight ZIP objective, FHFA's property scope and thresholds. Wider geography, new data and prospective logging need separate approval. No household financial data are needed.

## 9. Uncertainties, assumptions and limitations

This review uses the supplied snapshot and published source documentation. I did not download raw data, train new models or change the repository. The current ZCTA map is a historical proxy. The early years may cover a changing subset of ZIPs. A new design cannot restore blindness to previously reviewed outcomes. This product uses FHFA data but is neither endorsed nor certified by FHFA. A locked 2026–31 index experiment issued after 2026 data release would have to wait for the 2031 endpoint's publication. A five-year index change is different from the return on a particular home bought on the issue date.

## 10. Immediate next action

Open only **E01 • Reproduce M01 and separate market bias from ZIP error** after scope approval. Give the coding agent §6 E01, the pinned repository snapshot and private inputs. Require the reconciliation and error decomposition before any target change, external data collection or model fitting beyond parity. The first research decision is whether existing FHFA history supports a fair test of five-year local ranking.

