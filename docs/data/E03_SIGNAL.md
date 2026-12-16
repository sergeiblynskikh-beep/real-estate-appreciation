# E03 — Incremental value of direct local appreciation modeling

2026-12-16 · [Approved design v1.0 and execution record, issue #23](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/23) · base main 59f6bdc8fcff60d3d27c28e99568947fe350b37d.

## Proposed disposition

Accept completed research as a negative result. NO-GO for all three fitted models and for operational ZIP or townhome forecasts. Stop tuning this seven-feature regression architecture. Retain fixed one-year momentum as the strongest overall research benchmark; it still fails rank and selected-outcome coverage. Dynamic selection of fixed rules using matured outcomes does not improve it. E04 index transfer and F01 townhome data feasibility require separate authorization.

## Frozen design

Same E02 FHFA annual ZIP5 index, 155-ZCTA candidate universe, seven A predictors, frozen source/cache vintage, 26 annual origins 1995–2020, strict maturity s+5<T. Main and extra-year-lag native/common test rosters (26/25/25/25 groups per method); all outcomes previously examined. Unknown historical release dates and revised vintages: retrospective development only. No new sources, geographies, features or tuning.

Three arms use all mature A history with equal total weight per labeled year, normalized weights summing to one: raw_g_ols (raw g on raw X, intercept), local_ols (e=g-M on centered X, no intercept), local_ridge (same local target and features, weighted StandardScaler(with_mean=False) on mature training rows, fixed alpha=.1, no intercept). Predictor centering uses full observable native training roster before attaching labels. Common test sensitivity centers on the common observable test roster. M is the equal-weight mean of observed outcomes within the relevant frozen roster. Center each prediction on the full test roster for centered MAE/RMSE; observed-subset alternative also saved. Fixed-rule centered errors are descriptive, not calibrated forecasts. Fractional top-fifth ties, frozen selections, missing outcomes not replaced, stress quantiles from pooled mature training growth. Relative predictions are not absolute forecasts.

## Execution and integrity

| Stage | Commit | Owner-reported evidence |
|---|---|---|
| E03.1–3 | 0b9d0745668fee64dea6398663ad22bf32a4aaaa | Synthetic invariants PASS; 101/101 raw control groups, maximum score difference 1.279e-13, selection parity; 42669 frozen scores, 303 model groups; input/previous ledger integrity PASS |
| First E03.4–5 attempt | 11424b9304202dc424470a1e17ffe1a040898ba3 | 909 groups/27270 field comparisons reconciled, 101 matured incumbent groups, 526251 spatial scores frozen; coverage aggregation stopped because GroupBy.observed is a Boolean attribute, not the column. Incomplete run retained, not accepted. |
| Corrected E03.4–5 | 48812fe506255711a8f8eaac14324a0b92fedbaf | Explicit column indexing, added regression test PASS, same preceding counts, 7676/7676 usable spatial evaluation groups; all frozen inputs, rosters, ledgers unchanged |

Use src/local_models.py with --panel-run, --benchmark-run, --history-run; use src/spatial_validation.py with those plus --local-run. Separate unittest wrappers in tests/. Private E02/E03 execution artifacts and metadata are necessary. Owner executed all actual-data tests; assistant reviewed code and inspected aggregate terminal results, not raw records or private plots. No independent rerun or CI evidence. Metric reconciliation reuses scoring implementation; not an independent implementation.

## Main native results (26 origins)

| Method | Spearman | Lift pp | Positive % | Defined % | Stressed lift | Min selected coverage % | Centered MAE | Centered RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| raw_g_ols | -.102 | -.787 | 50 | 100 | -.998 | 93.103 | 6.465 | 8.634 |
| local_ols | -.062 | -.021 | 53.846 | 100 | -.458 | 89.655 | 5.902 | 7.841 |
| local_ridge | -.064 | -.107 | 53.846 | 100 | -.545 | 89.655 | 5.874 | 7.805 |
| momentum_1y | .144 | 2.658 | 76.923 | 100 | 2.281 | 93.103 | 5.691 | 7.729 |
| momentum_5y | .064 | 1.450 | 53.846 | 100 | 1.084 | 93.103 | 7.918 | 10.621 |
| reversal_1y | -.144 | -.581 | 34.615 | 100 | -.908 | 93.103 | 6.230 | 8.263 |
| reversal_5y | -.064 | .598 | 53.846 | 100 | .424 | 96.552 | 8.473 | 11.109 |
| historical_excess_shrunk | .033 | .663 | 69.231 | 100 | .376 | 93.103 | 6.242 | 8.366 |
| zero_excess | undefined | 0 | 0 | 0 | 0 | 97.203 | 5.675 | 7.569 |

Centered models reduce local error relative to raw regression, not below zero-excess error or momentum error. Ridge decreases centered RMSE by .036 pp relative to local OLS but worsens lift by .086 pp. Both rank negatively. Paired model lift differences versus momentum1: raw -3.444, local OLS -2.679, ridge -2.765; Spearman differences -.246/-.206/-.207; centered MAE differences .774/.211/.183; RMSE differences .905/.112/.077. Required full-calendar fitted lift is at least 3.658 pp and rank >=.20, with all other gates.

### Timing sensitivity — common roster, 25 origins

| Method | Main rank | Lag1 rank | Main lift | Lag1 lift | Main centered RMSE | Lag1 centered RMSE |
|---|---:|---:|---:|---:|---:|---:|
| raw_g_ols | -.094 | .045 | -.879 | .862 | 8.491 | 7.930 |
| local_ols | -.060 | .050 | -.032 | .890 | 7.687 | 7.604 |
| local_ridge | -.062 | .052 | -.200 | .914 | 7.652 | 7.569 |
| momentum_1y | .153 | .147 | 2.812 | 2.290 | 7.528 | 7.507 |

Lag sensitivity does not rescue fitted models. Do not choose the timing retrospectively.

## Temporal robustness

| Primary origin | Raw OLS lift | Local OLS lift | Ridge lift | Momentum1 lift |
|---|---:|---:|---:|---:|
| 1995 | -1.170 | -2.392 | -1.122 | 1.784 |
| 2000 | -3.563 | -3.541 | -3.612 | 7.606 |
| 2005 | 1.752 | -.329 | -1.320 | 3.200 |
| 2010 | .615 | 1.376 | 1.452 | .665 |
| 2015 | 1.873 | 7.372 | 8.191 | 3.349 |
| 2020 | -2.326 | -6.942 | -7.034 | -1.038 |

Both local fits positive in 2/6 primary windows. All fitted models fail rank, lift, consistency, selected coverage, missingness stress, disjoint-window, rate-regime, interval and incremental gates. Full coverage, latest historical roster and defined ranks pass. Momentum1 fails rank and selected coverage only. Matured incumbent fails rank, selected coverage and disjoint stability. All four timing/roster variants have zero ranking screen passes. Detailed offset and regime tables generated locally; exact subgroup values beyond terminal output were not inspected.

Matured incumbent chooses rule with highest mean lift among fixed rules on prior evaluation origins s+5<T; deterministic rule-name tie break, fallback momentum1. Main native chose momentum1 24 times and reversal5 twice; mean lift 2.505, rank .121, selected coverage min 93.103%. No advantage over fixed momentum1. Selection is retrospective using revised source vintage, not prospective validation.

### Moving-block resampling

10,000 noncircular draws, seed 21, complete annual cross-sections, consecutive origins, block lengths 5/7/10. Selection frequency is mean fractional top-fifth membership across origins; absent ZIP contributes zero. Report mean and max across all 155 ZIPs of the 90% resampled frequency interval widths (pp). Not a property-specific confidence guarantee.

| Method | Block | Lift lower90 | Lift upper90 | Mean frequency width pp | Max width pp |
|---|---:|---:|---:|---:|---:|
| raw_g_ols | 5 | -2.098 | 1.330 | 27.345 | 69.231 |
| raw_g_ols | 7 | -1.751 | 1.527 | 27.022 | 73.077 |
| raw_g_ols | 10 | -1.208 | 1.600 | 24.865 | 80.769 |
| local_ols | 5 | -1.279 | 2.889 | 23.573 | 69.231 |
| local_ols | 7 | -.904 | 3.087 | 23.156 | 73.077 |
| local_ols | 10 | -.699 | 3.047 | 21.440 | 76.923 |
| local_ridge | 5 | -1.495 | 2.889 | 23.623 | 69.231 |
| local_ridge | 7 | -1.110 | 3.103 | 23.331 | 73.077 |
| local_ridge | 10 | -.937 | 3.059 | 21.490 | 76.923 |
| momentum_1y | 5 | 1.152 | 4.718 | 20.769 | 57.692 |
| momentum_1y | 7 | 1.164 | 4.396 | 20.124 | 61.538 |
| momentum_1y | 10 | .982 | 3.885 | 17.792 | 61.538 |
| matured_incumbent | 5 | 1.154 | 4.342 | 21.217 | 50.000 |
| matured_incumbent | 7 | 1.186 | 3.838 | 20.248 | 50.000 |
| matured_incumbent | 10 | 1.084 | 3.519 | 17.742 | 53.846 |

Few effective blocks, overlapping historical periods and revised data limit inference. No absolute interval calibration attempted.

## Spatial robustness

Fixed medians of 155 candidate coordinate pairs; north/east boundary ties. NE41, NW37, SE37, SW40. Holdout: remove all held-out quadrant training history, recompute retained-geography training centering and excess; score held-out observable roster. Compare restricted fixed rules and original full-history historical excess. Drop: use full-trained scores and reselect within remainder, not refit. Min 20 forecastable/observed ZIPs and ten mature training years for holdout; observed count used only after scoring. All 7676 spatial groups usable, all 26 main-native dates usable for each quadrant/design. Frozen spatial ledger remains private.

| Design | Quadrant | Min roster | Min observed | Raw lift | Local OLS lift | Ridge lift | Momentum1 lift |
|---|---|---:|---:|---:|---:|---:|---:|
| Drop | NE | 89 | 89 | -.931 | -.166 | -.248 | 2.962 |
| Drop | NW | 85 | 85 | -1.361 | -.269 | -.383 | 2.457 |
| Drop | SE | 90 | 90 | -.504 | -.092 | -.064 | 2.736 |
| Drop | SW | 84 | 84 | -.423 | .342 | .322 | 2.161 |
| Holdout | NE | 27 | 27 | .068 | .069 | .237 | 1.574 |
| Holdout | NW | 31 | 31 | 1.044 | .785 | .863 | 2.478 |
| Holdout | SE | 26 | 26 | -.978 | -.149 | -.126 | 1.606 |
| Holdout | SW | 32 | 32 | -1.557 | -.890 | -.788 | 2.948 |

Matched strongest fixed-rule lift deltas, 26 dates per row:

| Design | Quadrant | Fixed hurdle | Raw delta | OLS delta | Ridge delta | Raw rank delta | OLS rank delta | Ridge rank delta |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Drop | NE | momentum1 | -3.893 | -3.128 | -3.209 | -.279 | -.215 | -.219 |
| Drop | NW | momentum1 | -3.817 | -2.725 | -2.840 | -.254 | -.211 | -.213 |
| Drop | SE | momentum1 | -3.240 | -2.828 | -2.800 | -.259 | -.226 | -.225 |
| Drop | SW | momentum1 | -2.585 | -1.819 | -1.840 | -.175 | -.152 | -.153 |
| Holdout | NE | reversal5 | -1.931 | -1.931 | -1.763 | -.099 | -.091 | -.095 |
| Holdout | NW | momentum1 | -1.434 | -1.693 | -1.615 | -.142 | -.159 | -.154 |
| Holdout | SE | momentum5 | -2.609 | -1.780 | -1.757 | -.161 | -.123 | -.128 |
| Holdout | SW | momentum5 | -5.499 | -4.831 | -4.730 | -.437 | -.340 | -.346 |

All three models lose to strongest fixed hurdle in every main-native spatial design. Momentum1 beats both relative models in every holdout and every drop design; positive drop lift >2 pp for every quadrant. Hurdles selected ex post over each whole matched schedule for diagnostic comparisons, not a deployable geographic strategy. Within-metro holdout is not independent geographic replication.

## Limits and next decision

No fitted arm is a candidate for promotion, no threshold changes, no model selection based on latest inspected outcomes. The observed momentum result warrants cross-index research, not recommendations. Actual release vintages, independent market replication, prospective performance, current eligibility and townhome-specific applicability remain unverified. Full private per-origin, coefficient/scale/rank diagnostics, paired tables and plots generated by scripts; plots and coefficient paths not inspected from the terminal output, no specific coefficient-stability claim. E03 does not test ten-year appreciation or individual property returns. Recommend E04 fixed-rule transfer across existing FHFA/Zillow indices under separate approved scope; prioritize F01 feasibility before investing in more ZIP model complexity. E06 new explanatory variables remain a distinct hypothesis, not a rescue fit on the same examined outcomes.

Exact-head owner approval required to merge the E03 record. Acceptance records a negative research finding only.
