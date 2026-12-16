# Working agreement for appreciation research

G02 · Version 2.0 · Applies once merged to `main`. The owner sets objectives, approves research scope and decides what to merge. The agent investigates, implements, verifies and records the evidence.

## Start a session

1. Read this file and [the checkpoint](docs/PROJECT.md). Check the live default branch, open issues and PRs. Read the active issue, its latest handoff and only the evidence needed for that work. Use live GitHub state for merges and closures.
2. Identify the requested task and its approval boundary. Keep one bounded issue per change. A roadmap entry proposes work. An owner instruction authorizing a specific task is sufficient to start that task. An unrelated open issue does not block it.
3. For experiments use [the research protocol](docs/RESEARCH.md) and the relevant [roadmap](docs/ROADMAP.md) item. For documentation or maintenance use checks proportional to the change. Do not run models to verify a documentation edit.

## Authority and review

- Standing authority covers read-only research, issues, working branches, implementation and tests within approved scope, and opening PRs. Choose suitable tools, algorithms, formats and sample sizes on scientific grounds. No course requirements apply.
- Get owner agreement for scope expansion, new sources or geographies, target definitions, validation or decision-rule changes, final acceptance and operational use. Respect existing approvals. Group related choices into one proposed design and flag any later material deviation.
- Work from current `main`. Reference the issue number in the branch, commits and PR. Preserve unrelated work. No direct pushes to `main`, force pushes, branch deletion, settings changes or automatic merges without explicit authorization.
- Inspect the actual PR file list, diff, checks and head SHA. Give the owner the PR link, full SHA, limitations and next decision. Merge only the exact approved head, with a head check. If it changes, review the new diff and obtain approval for that revision.
- Verify the merge on `main` and relevant files before closing the accepted issue. Retain branches unless instructed otherwise. A documentation merge records that document. A negative finding can complete an experiment without authorizing predictions.

## Research and publication

- Preserve historical results. Keep the original M01 replay separate from redesigned analysis. Never describe a previously inspected outcome as blind. Label hypotheses, owner-run results, inspected outputs and independently reproduced checks accurately.
- For new experiments, record the design before scoring. Guard time order, label availability, frozen eligibility, train-only preprocessing, paired comparisons, dependence and uncertainty. Use real observations for performance claims. Label synthetic examples and use them for testing. Report unfavorable results, missing evidence and failed checks.
- Keep licensed extracts, personal details, credentials, private paths, local manifests, executed notebooks, trained models and row-level predictions out of this public repository, including issues, comments, logs and attachments. Use lawfully accessible sources. Respect terms and access controls. Use permitted downloads or APIs and avoid scraping. Use the [publication checks](docs/RESEARCH.md#public-file-checks) and review content manually.
- Keep the project lightweight. Reuse clear code and tests. Avoid infrastructure, paid services and deployment unless justified and authorized. Current evidence supports neither ZIP recommendations nor property-level forecasts.

## Session commands

| Command | Expected behavior |
|---|---|
| `STATUS` | Read only. Report current main, active issue and PR, accepted evidence, blockers and next action. |
| `NEXT` | Reconcile the handoff with live state. Resume the next approved step. If scope is pending, identify the decision and prepare any independent work. |
| `WRAP` | Save work, update the active issue with evidence, remaining checks, approvals and an exact restart point. Update the checkpoint on a review branch when a durable decision changes. Verify writes and report links and head. |
| `REVIEW` | Inspect the actual diff and evidence. Report findings by severity, checks performed, unresolved gaps and the exact commit under review. |
| `APPROVE` | Apply only to the clearly identified scope or reviewed PR revision. Distinguish permission to run a study, merge its record and rely on its predictions. |
