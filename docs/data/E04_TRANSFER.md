# E04 · Does one-year momentum transfer across price indices?

**Proposed decision for [issue #25](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/25) · 2026-12-16.** Accept the completed retrospective experiment. Keep **NO-GO for ZIP selection and townhome forecasts**. None of 175 fixed-rule screens using available outcomes passed every criterion. Zillow momentum is a useful research benchmark against FHFA, but the evidence does not establish reliable transfer across the two indices.

The primary test fell short. Ranking ZIPs by recent FHFA growth produced a five-year advantage of 1.607 percentage points on Zillow, below the 2-point threshold. The reverse direction was stronger, but its advantage nearly halved when the input was a year older. Neither series isolates townhomes.

## Matched five-year results

For each year from 2001 through 2020, rank the ZIPs with an exact prior-year return in both series. Freeze the top fifth with fractional weights at ties. Measure the difference between its observed five-year growth and mean observed growth across the eligible ZIPs. Keep each outcome separate, leave missing selections unfilled and give each origin equal weight. At least 141 ZIPs qualified each year. All 20 origins were usable in all four directions.

| Ranking input | Growth measure | Mean Spearman | Mean lift (pp) | Positive origins | Lowest selected coverage | Stress resolved |
|---|---|---:|---:|---:|---:|---:|
| FHFA | FHFA | 0.090 | 1.367 | 14/20 | 93.103% | 20/20 |
| FHFA | Zillow | 0.103 | 1.607 | 13/20 | 96.552% | 19/20 |
| Zillow | FHFA | 0.269 | 3.204 | 17/20 | 96.552% | 20/20 |
| Zillow | Zillow | 0.155 | 2.739 | 15/20 | 96.552% | 19/20 |

Only Zillow to FHFA clears both the 0.20 rank and 2-point lift thresholds in this table. The other three directions already fall short on rank. Stress testing uses only mature history from the outcome series. One Zillow outcome year lacks enough history to resolve missing values under stress.

For ZIPs with both outcomes, the two realized growth rankings had mean Spearman 0.709 and mean top-fifth overlap of 64.938%. The mean absolute growth difference was 8.608 points. This measures disagreement between annual FHFA ZIP5 HPI and December all-homes mid-tier Zillow ZHVI. Neither is a ground truth for the other.

The **predictors** agreed less than the outcomes. One-year momentum scores had mean Spearman 0.409 and picked just 43.966% of the same top fifth. Even on identical ZIPs, the choice of index substantially changed the shortlist.

## Why the strongest result failed

Zillow momentum predicted an average 3.204-point advantage on FHFA and positive lift in 17 of 20 origins. Two checks prevented acceptance.

1. **Missing outcomes.** Assign missing selected ZIPs the mature outcome series' 10th percentile and missing unselected ZIPs its 90th percentile. Mean stressed lift remained positive at 3.010 points. All 20 stress tests were resolved, so the failed stress gate implies that at least one positive origin lost its advantage. The supplied aggregates do not identify the year.
2. **Dependence on particular periods.** Each of five starting offsets contains four non-overlapping five-year windows. With the 1995 anchor, the primary offset averaged 2.983 points and stayed positive after each deletion. Offset 1 (2001, 2006, 2011, 2016) averaged 1.924 points but fell to −0.066 when one window was removed. The rule requires positive results for every usable offset. The five offsets overlap each other.

All four directions failed at least one window deletion. Requiring both outcomes while preserving the original selections changed little. The final column shows this conditional diagnostic.

| Input → outcome | Failed main checks | Worst deletion (pp) | Both observed rank / lift (pp) |
|---|---|---:|---:|
| FHFA → FHFA | Rank, lift, selected coverage, windows | −0.903 | 0.089 / 1.365 |
| FHFA → Zillow | Rank, lift, consistency, stress, windows | −0.677 | 0.108 / 1.663 |
| Zillow → FHFA | Stress, windows | −0.066 | 0.269 / 3.202 |
| Zillow → Zillow | Rank, stress, windows | −2.613 | 0.158 / 2.749 |

## Uncertainty and market conditions

The 90% moving-block intervals below use consecutive annual cross-sections, 10,000 draws and seed 21. The five-year interval governs the screen. Longer blocks check sensitivity. All lower bounds were positive, but only four disjoint five-year windows support each offset. Resampling the same short history cannot establish prospective reliability.

| Input → outcome | 5-year blocks (pp) | 7-year blocks (pp) | 10-year blocks (pp) | Rising / falling rates (pp) | Positive / negative market (pp) |
|---|---:|---:|---:|---:|---:|
| FHFA → FHFA | 0.614–2.696 | 0.818–2.413 | 0.690–1.798 | 2.715 / 0.642 | 1.104 / 1.982 |
| FHFA → Zillow | 0.539–3.324 | 0.701–3.004 | 0.681–2.191 | 3.101 / 0.803 | 1.794 / 1.171 |
| Zillow → FHFA | 1.455–5.425 | 1.308–5.407 | 1.487–4.598 | 3.264 / 3.172 | 3.971 / 1.416 |
| Zillow → Zillow | 0.295–5.841 | 0.179–5.687 | 0.508–4.339 | 2.908 / 2.648 | 3.709 / 0.475 |

The prior annual mortgage rate rose in seven origins and fell in 13. Realized market growth was positive in 14 and negative in six. The market split uses future outcomes and serves only as a diagnostic. With five-year blocks, the mean width of the 90% selection-frequency range across 155 candidate ZIPs was 22.521 points for FHFA and 24.677 for Zillow. Maximum widths were 55 and 65 points. Which ZIPs were repeatedly selected depended on the historical periods sampled.

## Timing sensitivity

The comparison below holds both dates and ZIPs fixed across input timing choices. It covers 19 origins from 2002 through 2020. The extra lag shifts the feature year back one year and leaves the outcome window unchanged.

| Input → outcome | Main rank | Lagged rank | Main lift (pp) | Lagged lift (pp) |
|---|---:|---:|---:|---:|
| FHFA → FHFA | 0.074 | 0.059 | 1.166 | 1.053 |
| FHFA → Zillow | 0.087 | −0.004 | 1.405 | 0.868 |
| Zillow → FHFA | 0.255 | 0.129 | 2.999 | 1.598 |
| Zillow → Zillow | 0.146 | 0.061 | 2.523 | 1.390 |

On these matched dates, Zillow-to-FHFA positive lift fell from 16/19 to 10/19 with the extra lag. Main timing failed stress alone for that direction. Lagged timing also failed rank, lift, consistency and windows. No lagged direction clears either the rank or lift threshold. Restricting evaluation to ZIPs with both outcomes while retaining original weights changes the Zillow-to-FHFA lift to 2.996 and 1.596 points respectively. The timing sensitivity persists. Historical publication dates are uncertain and the June 30 cutoff in the following year is assumed. Revised index values and overlapping five-year windows limit interpretation.

## Other comparisons

- **Native coverage.** Using all eligible FHFA ZIPs and dates gave rank 0.016, lift 0.744 points and minimum selected coverage 84.615% over 44 origins. Zillow gave 0.151, 2.583 points and 96.667% over 20 origins. Both failed. Different dates and ZIPs prevent a direct comparison of these two figures.
- **Fixed rules.** The available-outcome totals comprise 0/60 momentum-tier and 0/115 seven-feature screens. Both tiers included one-year momentum, its reversal and a constant zero-excess control with undefined rank. The second added five-year momentum, its reversal and historical excess shrunk toward zero when ten mature years existed. The counts span native, common and timing-matched rosters under both timings. These are dependent comparisons. The supplied output does not give a total pass count for all conditional both-observed screens.
- **Fitted controls.** Only the 2020 main origin qualified. The common and timing-matched summaries were identical at reported precision. Five-year reversal had the highest matched fixed lift for each source. Every fitted control fell short on both lift and rank. The single origin is exploratory and provides no basis for choosing a new rule.

| Same-source fit | FHFA lift / difference from reversal (pp) | Zillow lift / difference from reversal (pp) |
|---|---:|---:|
| Raw growth OLS | −2.326 / −4.178 | 1.917 / −0.779 |
| Centered excess OLS | −6.942 / −8.794 | 2.028 / −0.667 |
| Fixed ridge | −7.034 / −8.886 | 1.128 / −1.567 |

## Coverage and reproducibility

- The [approved design](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/25) uses the existing 155 Minnesota ZCTAs and frozen inputs. FHFA contributed 6,340 annual observations across 145 ZIPs. Zillow contributed 3,851 across 149 ZIPs. The series shared 145 ZIPs.
- Native main momentum calendars cover 1977–2020 for FHFA and 2001–2020 for Zillow. The seven-feature calendar covers 1982–2020 for FHFA and 2005–2020 for Zillow. With ten strictly mature training years required in both series, only 2020 supports matched main fits. No lagged date qualifies. A single origin cannot demonstrate stability.
- [E04.1–4](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/commit/663c992993ed864bbbeca57ab561c4fbc8513cbc) froze 289,064 scores across 2,105 groups. The owner reported agreement with E02 across 43,110 scores and selections in 306 groups, 5,510 evaluations and unchanged inputs and ledgers. No independent replication of the private data has been performed.
- The owner supplied [E04.5 diagnostics](../../src/cross_index_diagnostics.py) output through the final retrospective execution pass. Postflight reported unchanged inputs, scores, rosters and prior ledgers. The excerpt starts with the gate table. It omits the initial reconciliation lines, exact local revision and plots. The [prepared runner](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/commit/8f211d7f91e9afad1052c50adb0c24c3edeb6eb6) checks the fixed scores, metrics, mortgage rates and agreement tables before printing results. The aggregate review independently checked screen totals, offset and regime means against the four reported lifts, and fitted comparisons. Private artifacts remain local.
- To repeat against the same private inputs, run `python src/cross_index.py --panel-run <E02.1> --benchmark-run <E02.4> --history-run <E02.5>` followed from the same directory by `python src/cross_index_diagnostics.py --cross-run <E04.1-4>`. The second stage reuses the recorded E02 paths. Keep full outputs for review.

**Proposed next decision.** Prioritize a separate F01 feasibility check for dated townhome sales and comparable units before further ZIP modeling. F01 and E05 each require owner approval. No ZIP, individual property, ten-year projection or operational rule is authorized by this result.
