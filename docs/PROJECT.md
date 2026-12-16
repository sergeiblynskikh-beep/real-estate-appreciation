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
| Research | E01–E03 accepted. [E04 cross-index tests](data/E04_TRANSFER.md) are complete under [#25](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/25). | Review E04 for acceptance. Prioritize a separate F01 feasibility decision. |
| Original analysis | M01 accepted and merged in [#11](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/11). The 2025 endpoints have been examined. | Preserve the reproduced results as the reference for later experiments. |
| Submission follow-up | [R01 / #12](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/12) is separate. | Use its issue for any requested submission work. It imposes no research prerequisites. |
| F01 · Townhomes | Part of the end goal. Implementation proposed. | Propose an early data availability check before investing further in ZIP research. Determine whether dated townhome sales, unit characteristics and association records can support the comparison. |

**For a new session** check [open issues](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues?q=is%3Aissue+is%3Aopen) and [pull requests](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pulls) for live state. Read the last handoff in the relevant issue. Earlier “pending” statements in historical evidence are snapshots. Use the merged decisions below for their disposition.

## Accepted comparison baseline

- **Geography.** 155 candidate Minnesota ZCTAs with 2025 representative points within 30 straight-line miles of either downtown Minneapolis or downtown St. Paul. Historical coverage was 145 FHFA ZIPs and 149 Zillow ZIPs. Eligibility varies by origin and required inputs.
- **Measures.** Zillow December All Homes mid-tier ZHVI and FHFA annual ZIP5 HPI cover different property populations and periods. Keep labels separate. Original cumulative nominal growth was `100 × (V[t+h] / V[t] − 1)`. The primary task used Zillow five-year growth. Supporting tasks used Zillow one-year and FHFA five- and ten-year growth.
- **Design.** Exact calendar endpoints and strict training maturity `s + h < T`. Historical mean and five-year CAGR extrapolation benchmarks, linear regression and a fixed decision tree. See the [original validation protocol](data/D01_VALIDATION.md) and [source manifest](data/D01_SOURCE_MANIFEST.md).
- **Evidence.** M01 records 262 development and 24 final evaluation rows. All four final machine learning candidates had negative R². The primary model's matched Spearman fell from 0.728 to −0.058. The final outcomes share a 2025 endpoint. Repeated rows and overlapping years cannot be counted as independent replications.
- **Replay evidence.** [E01](data/E01_REPLAY.md) reports owner-run 35/35 integrity, 155/155 geography reconciliation, fresh-process replay, 203/203 published metric checks, 286/286 ledger and error identity checks, and 61 origin-only eligibility rosters. Physical network disconnection and independent replication remain unconfirmed; revised historical inputs limit real-time claims. Primary final bias share was 80.619%, but centered error exceeded the constant mean benchmark and ranking remained negative.

## Research sequence

| Work | Decision to support |
|---|---|
| E01 · Replay | Reproduced; market bias dominant for primary final model but not all models. See [evidence](data/E01_REPLAY.md). |
| E02 · History and benchmarks | Longer history reduces absolute regression error versus truncated history, but worsens ranking; one-year momentum leads fixed ranking rules without passing every gate. [Evidence](data/E02_BENCHMARKS.md). |
| E03 · Relative performance | Centered OLS and fixed ridge reduce local error relative to raw OLS but fail ranking and all incremental screens; fixed momentum remains stronger across temporal and spatial checks. [Evidence](data/E03_SIGNAL.md). |
| E04 · Cross-index transfer | [Cross-index evidence](data/E04_TRANSFER.md) shows 0/175 fixed-rule passes on available outcomes. Zillow momentum against FHFA failed stress and window checks. |
| E05–E06 · Robustness | Does any signal transfer across measures and markets or improve with additional features? |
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
| E01 | [Replay and diagnostic evidence](data/E01_REPLAY.md), accepted; practical use remains NO-GO | [#20](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/20) |
| E02 | [History and benchmarks](data/E02_BENCHMARKS.md), accepted; zero predictive screen passes | [#22](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/22) |
| E03 | [Direct local modeling](data/E03_SIGNAL.md) accepted. Stop tuning the seven-feature fitted models. Operational use remains NO-GO. | [#24](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/24) |
| E04 | [Cross-index transfer](data/E04_TRANSFER.md), proposed acceptance of retrospective evidence. No operational use. | [#25](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/25) |

Update this checkpoint when the accepted evidence, decision or next work changes. Link a new aggregate result in the same PR. Use the issue for day-to-day progress and the verified merge link after acceptance.
