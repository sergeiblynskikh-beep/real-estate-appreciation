# E02 — Historical depth and fixed benchmarks

2026-12-16 · [Approved design v1.0 and execution evidence, issue #21](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/21) · base main 2563de400b836ac4d74c67f8abbcc50d699943b2.

## Proposed disposition

Accept execution evidence; NO-GO for predictive promotion (ranking and absolute). Retain one-year momentum as the strongest full-calendar fixed ranking hurdle and historical median as the strongest full-calendar absolute hurdle. Recommend separate E03 scope approval to test direct local excess modeling. No ZIP or townhome recommendation. The owner ran all actual-data checks locally; assistant reviewed source and reported aggregates. No independent rerun.

## Methods and reproducibility

Frozen D02 vintage and 155-ZCTA geography; FHFA ZIP5 annual index, not townhome-specific. No new sources or tuning. Seven A predictors, exact annual lags, origin-only roster, five-year nominal growth g, equal-weight mean of observed roster outcomes M, excess e=g-M. Unknown releases and revised vintages imply retrospective interpretation; June 30 T+1 assumed cutoff, extra-year feature lag sensitivity. Strict mature labels s+5<T. Fixed annual schedule through 2020, minimum ten mature training years and 50 forecastable ZIPs, report observed counts separately. Freeze scores and fractional top-fifth selection before evaluation; k=ceil(.2 roster), fractional exact ties, constants undefined rank, no replacement for missing outcomes. Stress missing selected labels at pooled mature training 10th percentile and others at 90th. Equal-origin aggregation. Extra-year lag freezes features at T-1, attaches T/T+5 outcomes afterward, tests native and common feature rosters. All A training uses same target within mode; raw-g weighted linear with intercept, each mature year equal weight. C eligibility only restricts training, not test. No E03 fits.

### Execution record

| Stage | Code commit | Owner-reported checks |
|---|---|---|
| Panel | 1f6d86d89ee32670f79eae698f829195e3c3780f | 35/35 original/staged pre/post, source 123/123, 155 geography, 6340 FHFA rows/145 ZIPs, 5556 A-eligible, exact lags and keys |
| Benchmarks | ca18ef58c0b2c13d0f54801c5703aa30c581b0b2 | Synthetic tests PASS, 142230 frozen score rows, 1010 groups, 26 main native and 25 lag/native and paired origins, staged 35/35 |
| History | b5b3476dee670c924c76546e51f2c4b559259ce1 | 6340/6340 original A flags reconciled, C flags recovered; 33608 score rows, 238 groups, 35/35 original/staged, no changes to prior scores |
| Diagnostics | f2a9ef112afcb468964486fb08882e8c227d35f4 | Synthetic tests PASS, 1248 groups and 31438 metric field comparisons, score/roster/selection keys PASS; no refit; hashes unchanged |

Scripts in src/ run via Python, with --self-test and private run-directory arguments (see usage). Panel and history depend on the private reviewed E01 runner and notebook; not a self-contained public raw-data pipeline. Owner's frozen artifacts, fingerprints, outputs and execution metadata retained privately. Diagnostic reconciliation reuses the same scoring function, not an independent implementation. Per-origin plot and detailed tables generated locally; images and raw rows not inspected by assistant. No separate automated CI evidence.

## Coverage and calendar

1975–2025 reference years, 26 feasible origins 1995–2020, all with >=50 observed outcomes. Six primary disjoint return windows; all four alternative offsets have five windows each.

| Origin | Roster | Observed | Mature years | Mature rows |
|---|---:|---:|---:|---:|
| 1995 | 116 | 116 | 10 | 645 |
| 2000 | 140 | 140 | 15 | 1186 |
| 2005 | 142 | 142 | 20 | 1848 |
| 2010 | 144 | 143 | 25 | 2551 |
| 2015 | 144 | 144 | 30 | 3268 |
| 2020 | 143 | 139 | 35 | 3986 |

Historical 1995 coverage below intended-use 132/155. Latest historical roster 143 is not evidence of current coverage. Minimum main native label coverage 97.203%.

## Fixed benchmarks (main native, 26 origins)

| Rule | Mean Spearman | Mean lift pp | Positive % | Stressed lift pp | Minimum selected coverage % |
|---|---:|---:|---:|---:|---:|
| Momentum 1y | .144 | 2.658 | 76.923 | 2.281 | 93.103 |
| Momentum 5y | .064 | 1.450 | 53.846 | 1.084 | 93.103 |
| Reversal 1y | -.144 | -.581 | 34.615 | -.908 | 93.103 |
| Reversal 5y | -.064 | .598 | 53.846 | .424 | 96.552 |
| Historical excess shrunk | .033 | .663 | 69.231 | .376 | 93.103 |
| Zero excess | undefined | 0 | 0 | 0 | 97.203 |

All nonconstant rules have 100% defined ranks. Historical excess uses sum of mature excess/(n+5); no history gives zero. Absolute historical mean/median use equal-year weights; median midpoint at exact half.

| Absolute rule | MAE pp | RMSE pp | Bias pp | Mean R2 |
|---|---:|---:|---:|---:|
| Zero growth | 31.567 | 32.556 | -24.274 | -20.265 |
| Historical mean | 24.559 | 25.985 | -.995 | -18.807 |
| Historical median | 23.972 | 25.379 | -3.631 | -16.125 |
| Trailing 5y | 30.918 | 32.790 | -1.896 | -26.442 |

Common roster 25 paired origins: momentum1 main/lag rank .153/.147, lift 2.812/2.290, positive origins 76/72%, stressed lift 2.420/1.879; other rules remain below momentum1. Main common calendar had 26 potentially viable dates before pairing, 25 actually scored.

## Training depth

2020 C rows/A in C years/latest10/full: 1922/1998/1435/3986 rows and 14/14/10/35 mature years. Identical A features and test keys; C flags from original verified panel.

| Linear arm | Origins | Rank | Lift pp | Positive % | Stress lift | MAE | RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| C rows | 5 | .129 | .664 | 40 | -2.135 | 39.159 | 41.070 |
| A in C years | 5 | .138 | .664 | 40 | -2.135 | 39.050 | 40.948 |
| Latest ten A years | 26 | .005 | .787 | 50 | .347 | 44.456 | 46.177 |
| Full A history | 26 | -.102 | -.787 | 50 | -.998 | 26.076 | 27.600 |

Paired differences (new minus old): C -> A_C, 5 origins 2016–20, lift 0, rank +.009, MAE -.109, RMSE -.122. A_C -> full on those dates, lift -4.389, rank -.525, MAE -27.154, RMSE -27.162. Latest10 -> full across 26, lift -1.574, rank -.107, MAE -18.379, RMSE -18.577. Longer history helps absolute error relative to truncated regression, not ranking; still worse than fixed absolute benchmark. Restricted arms have insufficient disjoint windows. On common roster, main/lag full lift -.879/.862, latest10 .804/1.621, both below momentum.

### Matched benchmark hurdles

| Arm | Best ranking rule | Extra lift | Rank delta | Best absolute rule | MAE improvement % | RMSE delta | MAE win % |
|---|---|---:|---:|---|---:|---:|---:|
| C rows | momentum5 | -1.072 | -.125 | trailing5 | -313.444 | 29.786 | 0 |
| A_C years | momentum5 | -1.072 | -.116 | trailing5 | -312.293 | 29.664 | 0 |
| Latest10 | momentum1 | -1.870 | -.139 | historical median | -85.445 | 20.798 | 3.846 |
| Full | momentum1 | -3.444 | -.246 | historical median | -8.777 | 2.221 | 30.769 |

Best rule chosen as ex-post fixed hurdle across identical dates, not deployable switching. No model passes either screen in any timing/roster variant.

## Stability and uncertainty

| Primary origin | Momentum1 lift | Latest10 lift | Full lift |
|---|---:|---:|---:|
| 1995 | 1.784 | -1.170 | -1.170 |
| 2000 | 7.606 | -3.528 | -3.563 |
| 2005 | 3.200 | 3.335 | 1.752 |
| 2010 | .665 | 2.242 | .615 |
| 2015 | 3.349 | 6.984 | 1.873 |
| 2020 | -1.038 | -1.898 | -2.326 |

Momentum1 means by offset 0–4: 2.594/3.006/1.503/2.816/3.381; leave-one-window-out minima 1.592/1.618/1.136/.613/1.413. Full means all negative; latest10 means negative in offsets 3/4, primary deletion min -.204.

| Regime | Origins | Momentum1 lift | Latest10 lift | Full lift |
|---|---:|---:|---:|---:|
| Rising rates | 9 | 4.216 | 1.217 | -1.077 |
| Falling rates | 17 | 1.833 | .560 | -.633 |
| Positive realized market | 20 | 2.846 | .297 | -1.670 |
| Negative realized market | 6 | 2.030 | 2.422 | 2.159 |

Rate change refers to feature reference year. Realized market grouping is diagnostic only.

| Moving block length | Momentum1 90% range | Latest10 range | Full range |
|---|---|---|---|
| 5 | [1.152,4.718] | [-1.490,3.936] | [-2.098,1.330] |
| 7 | [1.164,4.396] | [-1.643,4.291] | [-1.751,1.527] |
| 10 | [.982,3.885] | [-1.779,4.332] | [-1.208,1.600] |

10,000 noncircular moving-block draws, seed 21; require consecutive origins and at least two block lengths. Cross-section lift series retained intact. Small number of effective time blocks and reviewed outcomes constrain inference; not calibrated predictive intervals. Selection-frequency dispersion across blocks and absolute interval calibration not established. Absolute regime/uncertainty gates not fully evaluated because basic absolute screens fail.

## Decision and remaining limitations

Momentum1 passes lift, consistency, defined ranks, full coverage, latest historical roster, stress direction (zero sign reversals), all usable offset deletion checks, rate groups and block lower bound. Fails rank .144 vs .20 and selected coverage 93.103% vs 95%. No threshold relaxation. Zero passes across all four timing/sample variants. Latest10 and full both fail ranking, incremental and absolute screens. Conservative gate implementation requires weighted AND distinct selected coverage, no positive-to-nonpositive stress reversals and positive deletion results for all usable offsets. No evidence of operational readiness. Revised vintages, unknown releases, spatial dependence, overlapping windows, retrospective benchmark comparison, lack of independent geographic/prospective validation, unknown current coverage and property-level applicability remain limitations.

E03 is proposed, not authorized by this acceptance: compare raw-g linear control with within-roster centered excess least squares and fixed ridge under same rosters, mature labels and weights; compare against all fixed rules. Preserve negative findings, do not optimize E02 raw regression. F01 townhome data feasibility remains separately proposed. Exact-head owner approval required before merging.
