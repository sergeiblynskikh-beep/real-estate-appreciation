# A01 — Exploratory analysis acceptance

2026-12-13. Issue #8. D02 accepted with documented exceptions via PR #7, merge b536a5bd1938d79f146eef41dfa37869fa4606dc; issue #6 closed. Owner approves completed primary EDA and compact comparative assessment, defers detailed comparative EDA, retains all approved predictors and observations, and authorizes an acceptance PR and progression toward M01. Exact-head merge approval remains required.

Evidence below is owner-reported local notebook output and supplied visualizations, not assistant-run source-data tests. No raw or processed dataset, row-level extracts, personal criteria or private paths are published.

## Primary Zillow five-year EDA (Steps 45–48)

| Development origin | Matured labeled rows before predictor filtering | Native A | Native B | Matched C | Matched origin years | Matched ZIPs |
|---|---:|---:|---:|---:|---:|---:|
| 2012 | 1031 | 294 | 294 | 285 | 2 | 143 |
| 2013 | 1178 | 440 | 440 | 427 | 3 | 144 |
| 2014 | 1326 | 586 | 586 | 568 | 4 | 144 |

All matched counts agree with D01/D02. Feature completeness heatmap: geography and mortgage predictors 100% among matured labeled rows; five-year housing growth 28.52%, 37.35%, 44.27%; five-year housing volatility and positive years 28.52%, 37.35%, 44.19%. Short source history is the principal structural constraint. Adding C reduces native A/B sample by about 3% in these folds. Retain complete-case method. Latest matched sample 568 x 29: 26 float predictors, one float target, integer year and string ZIP; all non-null. info() output and describe() execution reported; full numeric describe output truncated in chat. Histogram and boxplot supplied: mean -18.86%, median -21.39%, SD 12.14 percentage points, negative 91.73%; origin years 2005–2008. Different origin periods and overlapping outcomes drive the distribution; no independent observations assumption.

| Predictor | Pooled Spearman | Mean within-origin Spearman |
|---|---:|---:|
| Mortgage 1y rate change | -0.763 | undefined |
| Past housing growth 5y | -0.568 | 0.013 |
| Past housing growth 1y | -0.540 | 0.008 |
| Payroll per employee | 0.211 | 0.242 |
| Payroll per employee growth 5y | -0.028 | 0.154 |
| Distance to Minneapolis | -0.094 | -0.164 |

National mortgage variables are constant within each origin year; correlations across four years do not establish geographical predictive power. Payroll is a workplace-based proxy, not resident earnings. These exploratory associations are not causal, nor evidence of future performance. Within-origin average correlations may conceal sign changes; constant predictors yield undefined correlations. The supplied correlation heatmap and fold-specific high-correlation list show housing 3y/5y growth r=0.980, 1y/3y r=0.958, year-end mortgage vs volatility r=-0.954, employment vs establishments r=0.870 in latest fold. Five centered mortgage features have rank at most 1/2/3 in 2/3/4-year training samples. Linear coefficients may be nonunique or unstable; use fixed candidate predictive comparisons, not causal coefficient claims. No feature removal or model tuning based on EDA.

Economic growth values >100%: 12/13/15 feature occurrences across matched folds; overlapping samples, not independent counts. Latest maximum 5y employment +293.35%, 5y payroll per employee +205.85%, 5y establishments +164.37%. Fifteen of fifteen recomputed growth values agree with cleaned underlying Census endpoints; five ZIPs affected. Both endpoint employment suppression flags blank for all fifteen checks; not independent verification of every disclosure/noise flag or actual economic cause. No specific calculation error identified. Retain observations, no clipping, winsorization, new imputation, deletion or new features. Earlier folds not retrospectively optimized from later EDA.

## Compact comparative descriptive assessment (Step 49)

| Source/horizon | Development origin | Matched training rows | Origin years | Mean cumulative growth % | Negative % |
|---|---:|---:|---:|---:|---:|
| Zillow 5y | 2012 | 285 | 2 | -26.03 | 100.00 |
| Zillow 5y | 2013 | 427 | 3 | -24.54 | 99.77 |
| Zillow 5y | 2014 | 568 | 4 | -18.86 | 91.73 |
| FHFA 10y | 2000 | 645 | 10 | 41.12 | 0.00 |
| FHFA 10y | 2002 | 849 | 12 | 48.96 | 0.00 |
| FHFA 10y | 2004 | 1073 | 14 | 58.49 | 0.00 |
| FHFA 5y | 2010 | 547 | 4 | 19.29 | 19.01 |
| FHFA 5y | 2012 | 823 | 6 | 5.50 | 46.17 |
| FHFA 5y | 2014 | 1102 | 8 | -1.18 | 59.80 |
| Zillow 1y | 2014 | 1126 | 8 | -1.69 | 65.90 |
| Zillow 1y | 2015 | 1268 | 9 | -0.95 | 58.52 |
| Zillow 1y | 2019 | 1819 | 13 | 1.29 | 40.96 |
| Zillow 1y | 2020 | 1955 | 14 | 1.47 | 38.26 |
| Zillow 1y | 2022 | 2228 | 16 | 2.40 | 33.66 |

All 14 sample counts match prior design. Primary training dominated by downturn; FHFA 10y training exclusively positive. Longer history does not imply balanced regimes. Comparative predictor completeness, correlations, detailed outlier investigations and plots explicitly deferred by owner, not marked passed. Horizons, source populations and dates differ; cumulative growth magnitudes are not directly comparable returns.

## Academic rubric and disposition

Owner supplied complete rubric: business problem 3 points (predictive/explanatory, dependent and independent variables, decision value); data preparation/model 3 points (types, missingness, ETL, info(), describe(), split and run algorithm); model evaluation/summary 4 points (algorithm justification, appropriate performance metrics, insights, suggested 250–500 words). All code, charts, comments and write-up in local Jupyter notebook. Predictive continuous regression: MAE/RMSE/R² and ranking metrics appropriate, not confusion matrix. Market-level nominal appreciation, not individual sale price/net return; screening benefit is conditional on validated ranking. Final summary and model performance still outstanding.

Acceptance with streamlined comparative scope: primary completeness, types, descriptive statistics, target plots, pooled/within-year correlation, multicollinearity, outlier calculations and comparative target summaries evidenced. No new protected outcome inspection reported during A01; prior D01 exposure limitation retained. D02 geography and clean-kernel/local-only confirmation remain waived; recommend full replay before submission. No models fitted or final scoring performed. A01 closes only after exact-head approved merge and verification.

## M01 handoff (after A01 merge)

Start primary Zillow 5y. Development origins 2012/2013/2014; strict train origin+h<test origin; matched rows 285/427/568 and test rows 141/142/141. Final origin 2020, outcome 2025 stays protected. Two benchmarks (matured-training mean, five-year CAGR extrapolation) plus fixed LinearRegression and DecisionTreeRegressor(max_depth=3,min_samples_leaf=30,random_state=42) for A/B/C. 8 methods x 3 folds = 24 matched development evaluations; also native-coverage results separately. Report MAE/RMSE in pp, R², Spearman, top ceil(20%) realized appreciation and difference vs same eligible mean with deterministic ZIP tie-break; undefined ranking metrics for constant predictions. Equal fold mean MAE then Spearman then simpler per D01; assess rank improvement over persistence and adequacy of evidence before locking model. Report per-fold metrics, rank stability, training origin-year depth and native denominators. No global fitting, extra hyperparameter search, new target or source, or holdout tuning. Supporting tasks remain authorized (FHFA 10y A/B, FHFA 5y and Zillow 1y A/B/C); prioritize primary end-to-end, preserve approved scope. Cross-source comparisons use common keys when compared directly and note different targets. Lock selection before final evaluation; no forecast until review. See D01_VALIDATION.md for complete protocol. 
