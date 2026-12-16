# Project charter and checkpoint

## Selection objective

**Identify the area and individual townhome with the strongest defensible appreciation potential among feasible choices over a five- to ten-year holding period.** Compare candidate homes across areas. Keep alternative areas in contention when an unusually favorable purchase price or better comparable sales could change the result.

| Decision | Evidence to test |
|---|---|
| Which areas merit a closer look? | Start with relative ZIP growth. Check whether the pattern holds for townhome sales in the relevant neighborhoods and developments. Test supply, demand, planned construction and access changes using only information known at the decision date. |
| Which development and unit offer the best opportunity? | Compare recent similar closed sales, starting within the development. Account for size, layout, end versus interior position, garage, condition, improvements and association obligations. Test whether any advantage is already reflected in the price. |
| How much would the conclusion change at another offer price? | Estimate current comparable value independently of asking price. Show the offer price at which a competing home becomes more attractive, holding the resale assumptions fixed. |

### Proposed comparison

For each horizon `h` of five and ten years, compare **cumulative nominal price gain** as `100 × (estimated resale value at h / assumed purchase price − 1)`. Use the same horizon across homes and show dollar gain alongside the percentage. Report expected market appreciation from today's estimated comparable value separately so that a discount at purchase is visible. Keep ownership costs, financing, improvements and net proceeds in a separate comparison. Flag association fees, reserves and special assessments as potential resale and cost risks without counting the same effect twice.

Use dated facts, explicitly identified assumptions and downside, base and upside scenarios. Include relevant public plans only at the status known on that date. Give the base case priority unless defensible probabilities support an expected value. Do not simply double a five-year forecast. Evaluate the ten-year horizon independently and label unsupported projections as scenarios.

The eventual **private shortlist** should show each home's area, comparable sales and their dates, assumed offer, appreciation ranges at both horizons, downside, uncertainties and what would change the order. Explain when the horizons disagree. Report a tie or insufficient evidence if plausible assumptions reverse the ranking. Keep addresses, personal eligibility filters and individual estimates private.

## Current decision

**NO-GO for forecasts, ZIP selection or individual townhome recommendations.** The accepted study established that the evaluated methods failed to demonstrate predictive reliability. Whether a different design can identify persistent local outperformance remains an open question.

The [E01–E08 roadmap](ROADMAP.md) addresses the initial area study. It tests five-year ZIP appreciation relative to the eligible Twin Cities market and evaluates absolute growth separately. The selection objective above defines the broader outcome. Proposed metrics, data sources and experiments still require approval before execution.

| Track | State | Next action |
|---|---|---|
| Research | [E01](data/E01_REPLAY.md) analytical checks completed as owner-reported; acceptance proposed in issue #19. | Review E01, then approve the E02 design before any new comparative scoring. |
| Original analysis | M01 accepted and merged in [#11](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/11). E01 reproduced the checked metrics. The 2025 endpoints have been examined. | Preserve M01 as the historical reference; treat examined outcomes as development evidence for new designs. |
| Submission follow-up | [R01 / #12](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/12) is separate. | Use its issue for any requested submission work. It imposes no research prerequisites. |
| F01 · Townhomes | Part of the end goal. Implementation proposed. | Seek separate approval for an early data availability check alongside E02 planning. Determine whether dated townhome sales, unit characteristics and association records can support the comparison. |

**For a new session** check [open issues](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues?q=is%3Aissue+is%3Aopen) and [pull requests](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pulls) for live state. Read the last handoff in the relevant issue. Earlier “pending” statements in historical evidence are snapshots. Use the merged decisions below for their disposition.

## Accepted comparison baseline

- **Geography.** 155 candidate Minnesota ZCTAs with 2025 representative points within 30 straight-line miles of either downtown Minneapolis or downtown St. Paul. Historical coverage was 145 FHFA ZIPs and 149 Zillow ZIPs. Eligibility varies by origin and required inputs.
- **Measures.** Zillow December All Homes mid-tier ZHVI and FHFA annual ZIP5 HPI cover different property populations and periods. Keep labels separate. Original cumulative nominal growth was `100 × (V[t+h] / V[t] − 1)`. The primary task used Zillow five-year growth. Supporting tasks used Zillow one-year and FHFA five- and ten-year growth.
- **Design.** Exact calendar endpoints and strict training maturity `s + h < T`. Historical mean and five-year CAGR extrapolation benchmarks, linear regression and a fixed decision tree. See the [original validation protocol](data/D01_VALIDATION.md) and [source manifest](data/D01_SOURCE_MANIFEST.md).
- **Evidence.** M01 records 262 development and 24 final evaluation rows. All four final machine learning candidates had negative R². The primary model's matched Spearman fell from 0.728 to −0.058. The final outcomes share a 2025 endpoint. Repeated rows and overlapping years cannot be counted as independent replications.
- **E01 replay.** Owner-run evidence: 35/35 frozen inputs, 155/155 geography keys, 18/18 chronological audits, 203/203 published metric checks, 40,618 predictions and 286/286 evaluation-group reconciliations. This addresses the prior D02 geography waiver and documents a fresh standalone-process replay with a Python network guard. Physical network isolation and independent execution are not established; revised historical inputs still limit real-time claims.
- **E01 diagnosis.** Primary final matched Zillow 5y linear B bias −20.524 pp explains 80.619% of squared error. Centered RMSE 10.063 pp remains worse than centered mean 8.596 pp; rank −0.058 and lift −0.917 pp are unchanged by common shifts. Bias dominates 10/18 matched locked-model evaluations, not all. Origin-only audit reconciles 61 rosters and 286 groups; minimum observed-label coverage 96.970%, 24 missing label instances. Final Zillow 5y has no missing labels among eligible ZIPs. No proof of as-of data availability or absence of selection bias.

## Research sequence

| Work | Decision to support |
|---|---|
| E01 · Replay | Reproduced reported baseline checks; common bias and local ranking failures are distinct. Acceptance proposed; see [evidence](data/E01_REPLAY.md). |
| E02 · History and benchmarks | Does restoring FHFA history help on the same test ZIPs, and which simple rules are hard to beat? |
| E03 · Relative performance | Does a model trained on local differences outperform those rules across distinct periods? |
| E04–E06 · Robustness | Does any signal transfer across measures and markets or improve with additional features? |
| E07 · Absolute growth | Does forecasting the regional component separately improve absolute error and uncertainty estimates? |
| E08 · Independent evidence | Does a locked procedure survive independent replication and prospective evaluation? |
| F01 · Townhome selection | On held-out townhome resales, does the proposed comparison improve on simple comparable-sales and area-only estimates at each horizon? Check repeated units, renovations, missing resales and performance in unseen developments. |

Follow the [research protocol](RESEARCH.md) and the decision gates in the roadmap. An unsuccessful test may end a line of research. Prioritize evidence over completing every item. Use the original model settings for the E01 parity check. Choose later methods on their scientific merits.

## Decision record

| Milestone | Disposition | Reference |
|---|---|---|
| G01 | Original governance and handoff conventions | [#2](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/2), [#4](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/4) |
| D01 | [Feasibility](data/D01_FEASIBILITY.md), five source families and validation design accepted | [#5](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/5) |
| D02 | [Preparation accepted with exceptions](data/D02_ACCEPTANCE.md) | [#7](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/7) |
| A01 | [Primary exploration and compact comparisons accepted](data/A01_ACCEPTANCE.md) | [#9](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/9) |
| M01 | [Modeling evidence accepted, practical use declined](data/M01_ACCEPTANCE.md) | [#11](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/11) |
| Roadmap | Independent review published, implementation proposed | [#14](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/14) |
| G02 | [Research working agreement](../AGENTS.md) and experiment workflow adopted | [#16](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/16) |
| Selection objective | Five- and ten-year area and townhome comparison defined | [#18](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/18) |
| E01 | [Replay and diagnosis](data/E01_REPLAY.md); proposed acceptance, no forecast promotion | [#19](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/19) |

Update this checkpoint when the accepted evidence, decision or next work changes. Link a new aggregate result in the same PR. Use the issue for day-to-day progress and the verified merge link after acceptance.
