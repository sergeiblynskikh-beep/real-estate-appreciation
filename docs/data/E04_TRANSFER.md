# E04 · Does one-year momentum transfer across price indices?

**Interim evidence for [issue #25](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/25).** The owner ran E04.1–4 on the frozen inputs. The aggregate terminal output was inspected. E04.5 diagnostics and final acceptance remain open. The operational decision remains **NO-GO**.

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

## Timing sensitivity

The comparison below holds both dates and ZIPs fixed across input timing choices. It covers 19 origins from 2002 through 2020. The extra lag shifts the feature year back one year and leaves the outcome window unchanged.

| Input → outcome | Main rank | Lagged rank | Main lift (pp) | Lagged lift (pp) |
|---|---:|---:|---:|---:|
| FHFA → FHFA | 0.074 | 0.059 | 1.166 | 1.053 |
| FHFA → Zillow | 0.087 | −0.004 | 1.405 | 0.868 |
| Zillow → FHFA | 0.255 | 0.129 | 2.999 | 1.598 |
| Zillow → Zillow | 0.146 | 0.061 | 2.523 | 1.390 |

No lagged direction clears either threshold. Restricting evaluation to ZIPs with both outcomes while retaining original weights changes the Zillow-to-FHFA lift to 2.996 and 1.596 points respectively. The timing sensitivity persists. Historical publication dates are uncertain and the June 30 cutoff in the following year is assumed. Revised index values and overlapping five-year windows limit interpretation.

## Coverage and reproducibility

- The [approved design](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/25) uses the existing 155 Minnesota ZCTAs and frozen inputs. FHFA contributed 6,340 annual observations across 145 ZIPs. Zillow contributed 3,851 across 149 ZIPs. The series shared 145 ZIPs.
- Native main momentum calendars cover 1977–2020 for FHFA and 2001–2020 for Zillow. The seven-feature calendar covers 1982–2020 for FHFA and 2005–2020 for Zillow. With ten strictly mature training years required in both series, only 2020 supports matched main fits. No lagged date qualifies. A single origin cannot demonstrate stability.
- [E04.1–4](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/commit/663c992993ed864bbbeca57ab561c4fbc8513cbc) froze 289,064 scores across 2,105 groups. The owner reported agreement with E02 across 43,110 scores and selections in 306 groups, 5,510 evaluations and unchanged inputs and ledgers. No independent replication of the private data has been performed.
- E04.5 must still reconcile the ledgers and agreement tables, assess missing outcomes, evaluate disjoint windows, rate regimes and moving blocks, and report the limited fitted controls. The original predictions and all private inputs stay local.
