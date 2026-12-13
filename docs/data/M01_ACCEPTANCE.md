# M01 — Modeling and validation acceptance

2026-12-13. Issue #10. A01 accepted via PR #9, verified merge 01fb56f29c9af1c61e44d93ae85492fcf5463a16; issue #8 closed. Owner approves M01 acceptance with completed development and holdout evaluations, negative business validation, no future forecasts, and deferral of additional model diagnostics. Exact-head merge approval and verification remain required.

## Evidence provenance and design

All results are owner-reported local Jupyter execution, not independently rerun. No notebook bytes or raw data inspected by assistant. The approved D01 protocol was retained: finite complete cases, target cumulative nominal index appreciation, strict training origin+horizon < prediction origin, separate matched and native samples; no added predictors or tuning. Historical mean and five-year CAGR extrapolation benchmarks, sklearn LinearRegression with default intercept, DecisionTreeRegressor(max_depth=3,min_samples_leaf=30,random_state=42). A/B/C contain 7/12/26 predictors; FHFA 10y A/B only. Model selection uses equal-fold mean matched MAE, then Spearman and simplicity. No change after scoring. Top ceil(20%) ranking uses ZIP ascending for exact prediction ties; constant predictions yield undefined ranking metrics. Errors are percentage points, not percentage relative errors. R² is relative to the test mean, not the training-mean benchmark.

Synthetic perfect-prediction and constant-prediction tests, 14 chronological development fold counts, final sample counts and maturity checks reported. Primary 24 matched + 36 native development rows, supporting 82 matched +120 native = 262 total (106 matched, 156 native); final 24 sample-method rows (12 matched, 12 native). These are evaluation rows, not independent trials or unique fitted models. Earlier feasibility inspected descriptive outcomes; protected holdouts were excluded from further selection, not guaranteed blind.

## Development results

Primary selection lock: issue #10 comment 7679815073, before scoring. Supporting selection lock: comment 7679956199, before their scoring and after primary result known. All 24 primary matched evaluations and 202 supporting development rows reported; complete detailed notebook output stays local. Selected candidates and benchmarks below.

| Task | Method | Matched mean MAE pp | RMSE pp | R² | Spearman | Defined ranking folds | Top20 advantage pp |
|---|---|---:|---:|---:|---:|---|---:|
| Zillow 5y | Linear B (selected) |14.791|16.493|-1.128|0.728|3/3|13.701|
| Zillow 5y | Mean |59.997|61.106|-26.903|undefined|0/3|undefined|
| Zillow 5y | Persistence |41.237|43.202|-13.451|-0.084|3/3|0.427|
| FHFA 5y | Mean (selected) |22.436|23.476|-9.220|undefined|0/3|undefined|
| FHFA 5y | Tree B (ML diagnostic) |23.609|24.881|-12.052|0.107|2/3|0.093|
| FHFA 5y | Persistence |38.275|39.921|-34.397|-0.430|3/3|-1.754|
| FHFA 10y | Linear A (selected) |42.123|43.345|-24.864|0.068|3/3|1.242|
| FHFA 10y | Mean |45.963|47.225|-29.198|undefined|0/3|undefined|
| FHFA 10y | Persistence |131.927|137.458|-219.241|0.018|3/3|2.861|
| Zillow 1y | Tree B (selected) |2.643|3.146|-1.051|0.559|1/5|1.122|
| Zillow 1y | Mean |6.405|6.853|-7.508|undefined|0/5|undefined|
| Zillow 1y | Persistence |3.898|4.374|-3.445|0.266|5/5|1.079|

Primary Linear B native mean MAE 15.830, RMSE 17.495, R² -1.505, Spearman .706, top20 advantage 13.638; native persistence MAE 41.157. Primary matched fold MAE 22.305/14.951/7.116; Spearman .656/.790/.738; predicted ranking common-ZIP correlations .763/.632/.837 (common count not reported). Only 2–4 training origin years per primary development fold.

FHFA 5y native B tree MAE 30.578 vs native mean 12.934; native A linear MAE 11.509 vs matched A linear 79.097, average training counts 2837 vs 824, different samples. Coverage finding, not selection change. FHFA 5y tree B matched MAE 9.718/15.143/45.966; rank defined twice, large cutoff ties, constant last fold. FHFA 10y Linear A matched/native mean MAE 42.123; fold MAE 15.800/50.651/59.917; Spearman -.196/.109/.292. Zillow 1y Tree B native MAE 2.853, Spearman .569 (1/5); matched fold MAE 5.203/2.119/1.744/2.941/1.210, constant predictions in four folds, 105 tied at cutoff in 2014. Defined-fold mean rank statistics must not imply performance across all folds. Further fold metrics in issue comments and local notebook.

## Final sample audit

| Task | Origin | Sample | Train | Test | Training origin years | Latest training outcome |
|---|---:|---|---:|---:|---:|---:|
| Zillow 5y |2020|Matched|1410|137|10|2019|
| Zillow 5y |2020|Native|1470|148|10|2019|
| FHFA 5y |2020|Matched|1922|128|14|2019|
| FHFA 5y |2020|Native|3986|139|35|2019|
| FHFA 10y |2015|Matched|2551|140|25|2014|
| FHFA 10y |2015|Native|2551|140|25|2014|
| Zillow 1y |2024|Matched|2516|149|18|2023|
| Zillow 1y |2024|Native|2653|149|18|2023|

All final outcomes end 2025. All counts match pre-approved design. FHFA 10y matched/native have identical counts and reported metrics; since A is a subset of B, these are not independent evidence. Direct key-identity assertion not separately reported.

## Final holdout results

Evidence: issue #10 comments 7679870995 (primary) and 7679999355 (supporting). Each row below represents matched or native method; FHFA 10y repeated rows consolidated here only.

| Task/sample | Method | MAE pp | RMSE pp | R² | Spearman | Top20 advantage pp |
|---|---|---:|---:|---:|---:|---:|
| Zillow 5y matched | Mean |11.439|12.673|-1.173|undefined|undefined|
| Zillow 5y matched | Persistence |16.396|20.371|-4.616|-0.226|-0.462|
| Zillow 5y matched | Linear B |21.685|22.859|-6.071|-0.058|-0.917|
| Zillow 5y native | Mean |11.512|12.713|-1.278|undefined|undefined|
| Zillow 5y native | Persistence |15.923|19.874|-4.566|-0.210|-0.528|
| Zillow 5y native | Linear B |21.632|22.753|-6.296|-0.043|-0.843|
| FHFA 5y matched | Mean (selected) |24.147|24.801|-18.219|undefined|undefined|
| FHFA 5y matched | Persistence |9.853|11.624|-3.222|-0.219|-2.205|
| FHFA 5y matched | Tree B diagnostic |4.193|5.753|-0.034|undefined|undefined|
| FHFA 5y native | Mean |11.703|12.707|-3.892|undefined|undefined|
| FHFA 5y native | Persistence |9.633|11.403|-2.940|-0.177|-2.068|
| FHFA 5y native | Tree B diagnostic |5.612|6.750|-0.380|undefined|undefined|
| FHFA 10y matched/native | Mean |16.403|19.732|-1.476|undefined|undefined|
| FHFA 10y matched/native | Persistence |50.808|52.623|-16.610|0.095|4.276|
| FHFA 10y matched/native | Linear A |16.563|21.078|-1.825|-0.465|-11.198|
| Zillow 1y matched | Mean |1.334|1.977|-0.152|undefined|undefined|
| Zillow 1y matched | Persistence |3.356|3.650|-2.924|0.226|0.791|
| Zillow 1y matched | Tree B |1.593|2.092|-0.289|undefined|undefined|
| Zillow 1y native | Mean |1.362|2.004|-0.183|undefined|undefined|
| Zillow 1y native | Persistence |3.356|3.650|-2.924|0.226|0.791|
| Zillow 1y native | Tree B |1.601|2.097|-0.296|undefined|undefined|

Primary matched eligible market mean 20.233%, top20 linear actual 19.315%, persistence 19.771%, 28 selected; native mean 20.561%, top20 linear 19.718%, persistence 20.033%, 30 selected. FHFA 5y mean 32.161/32.295%, persistence top20 29.956/30.227%, 26/28 selected. FHFA 10y mean 68.757%, linear top20 57.560%, persistence 73.033%, 28 selected. Zillow 1y mean 1.673%, persistence top20 2.463%, 30 selected. All reported nonconstant final predictions have cutoff count 1; all constant rankings undefined.

## Disposition and limitations

Academic modeling completed; business validation NO-GO. Primary development advantage did not generalize (MAE 14.791 to 21.685, Spearman .728 to -.058). Historical mean lower final MAE than ML candidate in three tasks. FHFA 5y diagnostic tree reduces final error but yields constant predictions by evaluation function tolerance; it cannot rank ZIPs and one period cannot validate regional forecasting. Do not promote diagnostic after holdout. FHFA 10y linear negative rank; Zillow 1y tree constant and worse than historical mean. All ML candidates negative holdout R². No forecast, model deployment, market ranking or individual-property recommendation justified. No further tuning or selection. Do not imply causal findings or guaranteed financial value.

Limitations retained: revised historical vintages and incomplete release timing; 2025 ZCTA geography proxy; FHFA vs Zillow different measures/populations; overlapping outcome horizons and spatial dependence; narrow primary training periods and multicollinearity, temporal market changes plausible but not proven causes. Supporting tasks share geography/sources/2025 endpoint and were selected after primary result known under pre-registered design; not independent replications. D02 source/cache verification passed as reported but clean-kernel/local-only confirmation and geography recalculation waived. A01 detailed comparative EDA deferred. Additional supporting cross-origin predicted rank stability and direct cross-source common-key evaluation not performed; owner explicitly defers further diagnostics. FHFA 10y key identity not separately asserted. No post-holdout re-selection or new source. No raw data or private information published. All reported results are local owner output, not independent verification.

## R01 handoff

After exact-head approved merge and verification, close #10 and open R01. User's 10-point rubric: business problem (3), data preparation and algorithm (3), evaluation and 250–500-word summary (4). Draft summary supplied at Step 58; owner must insert/review it in local notebook. Include predictive problem, target/predictors, decision value, data sources, types/info, missingness and ETL, describe, chronological splits, algorithms, metrics and limitations. Report negative result accurately and no forecast. All code, plots and comments in notebook. Confirm rendered outputs and actual saved notebook; recommend full local clean-kernel replay of frozen inputs without network refresh, with no changes to selection or method. If not completed, disclose. No independent notebook review until supplied or owner confirms. No further modeling required. Academic acceptance separate from predictive deployment. Future research is a separate owner-approved scope.
