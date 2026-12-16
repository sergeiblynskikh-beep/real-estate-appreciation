# Project charter and checkpoint

## Current decision

**NO-GO for forecasts or ZIP selection.** The accepted study established that the evaluated methods failed to demonstrate predictive reliability. Whether a different design can identify persistent local outperformance remains an open question.

The research objective is to test five-year ZIP appreciation relative to the eligible Twin Cities market, with a separate evaluation of absolute growth. The [roadmap](ROADMAP.md) describes a proposed research design. Its source choices, thresholds and experiments remain proposals until approved.

| Track | State | Next action |
|---|---|---|
| Research | E01 proposed. No research run authorized by publishing the roadmap or updating governance. | Agree on E01 scope, locate the frozen private inputs and verify them before replay. |
| Original analysis | M01 accepted and merged in [#11](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pull/11). The 2025 endpoints have been examined. | Preserve the results as the reference for E01. |
| Submission follow-up | [R01 / #12](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/12) is separate. | Use its issue for any requested submission work. It imposes no research prerequisites. |
| Individual properties and ownership costs | F01 deferred. | Separate scope and evidence would be needed. |

**For a new session** check [open issues](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues?q=is%3Aissue+is%3Aopen) and [pull requests](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/pulls) for live state. Read the last handoff in the relevant issue. Earlier “pending” statements in historical evidence are snapshots. Use the merged decisions below for their disposition.

## Accepted comparison baseline

- **Geography.** 155 candidate Minnesota ZCTAs with 2025 representative points within 30 straight-line miles of either downtown Minneapolis or downtown St. Paul. Historical coverage was 145 FHFA ZIPs and 149 Zillow ZIPs. Eligibility varies by origin and required inputs.
- **Measures.** Zillow December All Homes mid-tier ZHVI and FHFA annual ZIP5 HPI cover different property populations and periods. Keep labels separate. Original cumulative nominal growth was `100 × (V[t+h] / V[t] − 1)`. The primary task used Zillow five-year growth. Supporting tasks used Zillow one-year and FHFA five- and ten-year growth.
- **Design.** Exact calendar endpoints and strict training maturity `s + h < T`. Historical mean and five-year CAGR extrapolation benchmarks, linear regression and a fixed decision tree. See the [original validation protocol](data/D01_VALIDATION.md) and [source manifest](data/D01_SOURCE_MANIFEST.md).
- **Evidence.** M01 records 262 development and 24 final evaluation rows. All four final machine learning candidates had negative R². The primary model's matched Spearman fell from 0.728 to −0.058. The final outcomes share a 2025 endpoint. Repeated rows and overlapping years cannot be counted as independent replications.
- **Unresolved checks.** D02 reports 35/35 source and cache fingerprints, 48/52 feature checks and 18/18 chronological audits. Independent geography checks and confirmation of clean offline execution were waived. Saved output inspection does not resolve these gaps. Revised historical inputs also limit real-time claims.

## Research sequence

| Work | Decision to support |
|---|---|
| E01 · Replay | Can the original results be recovered, and how much squared error is shared market bias? |
| E02 · History and benchmarks | Does restoring FHFA history help on the same test ZIPs, and which simple rules are hard to beat? |
| E03 · Relative performance | Does a model trained on local differences outperform those rules across distinct periods? |
| E04–E06 · Robustness | Does any signal transfer across measures and markets or improve with additional features? |
| E07 · Absolute growth | Does forecasting the regional component separately improve absolute error and uncertainty estimates? |
| E08 · Independent evidence | Does a locked procedure survive independent replication and prospective evaluation? |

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
| G02 | [Research working agreement](../AGENTS.md) and experiment workflow, effective on merge | [#15](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/15) |

Update this checkpoint when the accepted evidence, decision or next work changes. Link a new aggregate result in the same PR. Use the issue for day-to-day progress and the verified merge link after acceptance.
