# Real estate appreciation in the Twin Cities

Which Twin Cities areas and individual townhomes offer the strongest appreciation potential over the next **five to ten years**, given a realistic purchase price, information available today and explicit assumptions?

The aim is a private shortlist that explains which homes stand out, what could change the ranking and how much confidence the evidence supports. The first research question is whether ZIP-level growth can be ranked reliably over five years. A promising area still needs a separate check against comparable townhome sales and the specific unit's price.

**Current verdict — NO-GO for forecasting and market selection.** In the matched 2020–2025 Zillow test, linear regression had a mean absolute error of 21.685 percentage points versus 11.439 for the historical mean. Its top fifth of ZIPs underperformed the eligible market by 0.917 points. See the [full results and limitations](docs/data/M01_ACCEPTANCE.md).

## Where to start

| Goal | Read |
|---|---|
| Find the current decision and next task | [Project checkpoint](docs/PROJECT.md) |
| Define the area and townhome decision | [Selection objective](docs/PROJECT.md#selection-objective) |
| Understand the initial five-year area study | [Research roadmap, E01–E08](docs/ROADMAP.md) |
| Design or reproduce an experiment | [Research protocol](docs/RESEARCH.md) and [experiment template](.github/ISSUE_TEMPLATE/experiment.md) |
| Contribute or resume an agent session | [Working agreement](AGENTS.md) |

Use **NEXT** to continue the approved task, **STATUS** for a read-only update, **WRAP** for a restart point and **REVIEW** for a full review. Routine responses focus on changes and decisions. Ask for detail at any time. Check the active issue for work newer than the merged checkpoint.

## Working locally

This public repository contains the research record and workflow. The original notebook, source extracts and run outputs are private. Cloning the repository alone cannot reproduce the original metrics. No software installation is needed to review the evidence.

Use `local/` for private notebooks, manifests and configuration, `data/` for frozen inputs and working datasets, and `outputs/` for run artifacts. Keep the original directory layout intact when replaying a frozen study. See [local setup and publication checks](docs/RESEARCH.md#local-setup).

The indices measure nominal market appreciation. An individual home's resale value and net return after costs require separate evidence. This research provides no investment recommendation or guarantee of returns.

## Local summaries

Keep the full run and logs locally. Share the completion line and a short aggregate report. On failure, share the failed step and sanitized exception. Remove private paths and identifiers. The agent should request only missing evidence.

For **E04.5**, after the runner prints its final completion line, use the same Python environment with pandas installed.

```sh
python tools/e04_brief.py
```

The helper accepts exactly one E04 diagnostics folder in the system temporary directory by default. If there are multiple runs or the folder moved, pass the exact output folder as the first argument. It reads existing aggregate tables and the run metadata, without scoring or writing files.

The report shows the revision, passing screens, primary momentum failures, coverage, uncertainty, rate sensitivity and exploratory model comparisons. It omits detailed secondary tables and execution checks. Keep the original evidence for review. The summary alone cannot establish run integrity or approval.
