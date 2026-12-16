# Research protocol

Use this guide for a replay or an experiment. [AGENTS.md](../AGENTS.md) covers authority and review. The [checkpoint](PROJECT.md) records accepted decisions. The [roadmap](ROADMAP.md) provides proposed methods and thresholds. No fixed sample size, model family or deliverable format applies across studies.

## One issue, one decision

1. **Specify the comparison.** Use the [experiment issue template](../.github/ISSUE_TEMPLATE/experiment.md). State the decision, hypothesis, control, change, fixed inputs, eligible population, test schedule and what would make you stop. A replay can use a parity check in place of a performance hypothesis.
2. **Record the design before scoring.** After scope approval, put the agreed specification in a dated issue comment or versioned file. Link that version from the results. Include the base commit, data vintage IDs, candidate list, benchmarks, metrics, missing-data rules and decision thresholds. Identify previously inspected outcomes. A material change gets a new version with its reason and timing. Keep the original visible.
3. **Run and record.** Use a private run folder such as `outputs/E02/run-01/`. Record the actual code commit or patch, command, environment, configuration, random seeds, input hashes, exclusions, predictions and checks so the run can be repeated. For a notebook, save the exact copy and execution order privately.
4. **Compare and decide.** Publish permitted aggregate evidence in `docs/data/<ID>_<TOPIC>.md` and link it from the checkpoint. Report attempted variants, including failures, differences from the plan, uncertainty, the decision and the next action. One record can cover multiple runs of the same controlled comparison.

For example, to ask whether older history helps, keep the test dates, test ZIPs, predictor set, estimator and weighting fixed. Change only the training years. Show any dates available solely to the longer-history arm separately.

## Local setup

The public tree holds documentation, permitted summaries and reproducible code as it is added. Use private storage for source files and run artifacts. The following layout is a convenience for local work. An existing frozen study can keep its own paths outside the repository.

| Location | Intended contents |
|---|---|
| `data/raw/<source>/<vintage>/` | Immutable source downloads and their provenance |
| `data/processed/` | Regenerable derived panels and feature caches |
| `local/` | Executed notebooks, local settings, private manifests and isolated replay copies |
| `outputs/<ID>/<run>/` | Predictions, diagnostics, run logs and fitted models |
| `src/` and `tests/` | Shared transformations, evaluation code and tests using small synthetic inputs when needed |
| `docs/data/` | Public methods and permitted aggregate evidence |

Record dependencies and a repeatable command with the first runnable implementation. For each external source record official URL, permitted use, access date, vintage, units, coverage, property type, geographic grain, observation date, publication date and transformations. Preserve suppression flags and distinguish missing data from zero. Keep exact paths and input hashes private.

### Replaying M01

- Start from the [D02 evidence](data/D02_ACCEPTANCE.md), [M01 results](data/M01_ACCEPTANCE.md) and the E01 instructions in [the roadmap](ROADMAP.md). Verify 34 source files and one derived cache against both existing manifests **before** executing any cells. Disable downloads, cache writes and baseline generation in an isolated copy.
- Keep the original joins, folds, sample definitions, benchmarks, tie rules and model settings for parity. Check geography independently. Compare saved and reproduced counts, scores, missing values and undefined ranks. Report the precision used. Preserve the original evidence if any mismatch appears.
- If inputs are missing or differ, document the exact gap and proceed with independent checks. A new vintage gets its own baseline. Never refresh historical inputs and describe the result as a replay.
- Compute new diagnostics separately. For prediction error `d = prediction − actual`, check `mean(d²) = mean(d)² + mean((d − mean(d))²)` per origin. A shared shift preserves ZIP ordering. Report ranking and common bias separately.

## Designing new forecasts

| Risk | Check before interpreting results |
|---|---|
| Information from the future | Separate reference period, actual publication, prediction cutoff and label release. For origin `T` use exact horizons and the standing buffer `s + h < T` for training origin `s`, plus label availability by the cutoff. Enforce as-of dates on features. Mark revised or unknown vintages as retrospective. |
| Selection through future coverage | Freeze eligible ZIPs and predicted selections using observable inputs, then attach outcomes. Report eligible, scored, missing and selected counts. Never backfill missing winners. Predefine missing-label sensitivity. |
| Leakage through transformations | Fit scaling, imputation and selection on training rows only. Compute same-date peer features from the observable roster. A realized future market average belongs only in mature targets and evaluation. Test that changing future values leaves earlier scores and membership unchanged. |
| Confounded comparisons | Compare methods on identical source, period and ZIP keys. Also report native coverage. When adding a source, show the full baseline, restricted baseline and augmented fit on the restricted sample. |
| Dependence and model selection | Use chronological walk-forward folds. Restrict tuning to earlier mature inner folds. Count distinct training years, disjoint windows and geographic groups. Check sensitivity to omitted periods and areas. Keep entire cross-sections together in time-block resampling. Disclose when uncertainty cannot be estimated reliably. |
| Reusing examined outcomes | Treat all previously reviewed folds as development evidence for new designs. Lock any independent geography or prospective test before access. Log exposure. A revision after scoring cannot reuse the same test as independent confirmation. |

## Evidence and decisions

Use separate conclusions for ZIP ranking and absolute growth. Define units, tie policy, weighting, viable folds and the minimum useful gain in advance. Preserve each origin's result before averaging. Show the number of distinct mature training years and evaluation windows alongside ZIP-year counts. Explain why the observed variation supports the method and intended claim.

- **Ranking** — Compare with simple momentum, reversal or historical local rules. Report Spearman, realized top-fifth lift over the eligible market in percentage points, lift over the strongest prespecified rule, ties, coverage and consistency. Constant predictions have undefined ranking. Count and explain every undefined fold.
- **Absolute appreciation** — Compare with feasible historical and persistence forecasts. Report MAE, RMSE, signed bias, R², and interval coverage and width when supported. Separate the realized test mean used in R² from an available benchmark forecast.
- **Interpretation** — Distinguish nominal index changes from individual resale values and net returns. Separate predictive association from causation. Classify evidence as owner-reported, output-inspected or independently rerun. Describe unverified assumptions and waived checks.
- **Decision** — State GO, CONDITIONAL GO or NO-GO for the tested output, population and horizon. A GO for further research does not confer operational approval. Reject a weak model, keep a competitive simple rule or report inadequate evidence when warranted.

## Public file checks

For a local Git checkout, stage only the intended files and run these checks from the repository root.

```sh
git diff --cached --name-status
git diff --cached --check
git ls-files --cached --ignored --exclude-from=.gitignore
git diff --cached
```

Expect no whitespace diagnostics and no tracked files matching the project ignore rules. Inspect unexpected matches before publishing. Ignore rules do not protect already tracked files, text pasted into Markdown or earlier commits. Inspect every outgoing commit, including file contents, for private data. With GitHub-only editing, check the proposed content before upload and verify the resulting diff and changed paths afterward.

## Handoff

Keep progress in the issue. A short update should give the last verified commit or run ID, what was checked and by whom, exceptions, any pending decision and the next reproducible step. Link the PR and evidence instead of copying the full history.
