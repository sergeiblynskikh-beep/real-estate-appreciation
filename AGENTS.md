# Project governance — v1.0 (active)

Effective 2026-12-13 upon owner approval and verified merge of G01 (PR #2; merge 7b8bea555124a4d80dfb061ed05a5caccd0bde8f). This repository is the source of truth for scope, decisions, validation evidence and handoffs.

## Working rules
- Owner defines objectives, approves scope changes and merge decisions; assistant researches, implements, tests and documents. The student reviews and understands all submitted work.
- Read this file, docs/PROJECT.md and open issues at the start of each session. Work on one bounded issue at a time; use an issue ID in branch, commit and PR descriptions.
- Preserve main as the accepted baseline. No direct writes to main except the initial empty-repository bootstrap. No force-push, branch deletion, repository setting change or auto-merge without explicit approval.
- Standing authorization after G01 acceptance: read-only research; create/update issues and working branches; bounded implementation and validation within an approved work item; open PRs and record evidence. Do not merge until the owner approves the specific verified head SHA. New sources, target definitions, validation design, scope expansion and final acceptance require owner approval.
- A PR must identify scope, changed files, acceptance criteria, actual checks/results, limitations and next action. Do not claim tests or downloads that were not performed. Verify the actual PR diff/head before seeking approval and verify main after merge. Close issues only after acceptance; retain branches unless separately authorized.
- Keep governance lightweight: no production infrastructure, deployment, paid services, complex CI or dashboards for the academic phase. Changes outside the current issue go into the backlog.

## Research integrity and data safety
- Use real, lawfully accessible public data; record source URL, retrieval date, vintage, license/terms, geographic grain, property type, units, date coverage, and transformations. Public access does not imply redistribution rights.
- This repository is public. Do not commit personal financial information, household details, private addresses, credentials, employer information, licensed raw extracts or personal purchase criteria. Do not scrape or circumvent access controls. Keep local data and secrets ignored; only publish reproducible code and permitted, non-sensitive aggregate outputs.
- Use Python/Jupyter and course-approved algorithms. Report data quality, missingness, sample counts, exclusions and assumptions. Never fabricate observations, metrics or conclusions.
- Define approved horizon labels using exact comparable periods; keep predictors available at the historical decision date and exclude future information. Fit preprocessing on training data only. Use chronological as-of-date validation: training labels must have matured by each test prediction origin; overlapping horizons and geographic dependence must be disclosed. Do not substitute a random split when history is insufficient.
- Compare models with a simple historical benchmark. Report holdout MAE/RMSE/R², ranking performance if feasible, coverage and uncertainty. Freeze the test set before tuning. Historical revised data may not represent real-time vintages; disclose this.
- Distinguish geographic price indices from individual residential property values, nominal appreciation from net investment return, and predictive associations from causal effects. If the model cannot be validated credibly, report that limitation instead of implying forecast reliability.
- Do not make purchase recommendations or guarantees from the academic model. Property-level and ownership-cost evaluation is a separate future phase.

## Session commands
- STATUS: read repository state, accepted baseline, active issue, blockers and next action.
- WRAP: at session end, verify current repository/issue/PR state; record completed work, evidence and provenance, accepted decisions, pending approvals, blockers/limitations, exact restart point and next bounded task in the active issue and checkpoint on a review branch. Verify writes and report links/head; do not auto-merge or close unfinished issues. Exclude private paths, raw datasets and personal criteria. Save notebook locally; distinguish owner-reported results from assistant-run checks.
- NEXT: read the latest accepted checkpoint plus active issue and pending PR/handoff; reconcile any differences, resume the exact next bounded task within approved scope, and stop at approval gates. A pending documentation PR is not a new approval.
- REVIEW: inspect current changes and evidence; report gaps and the exact head for approval.
- APPROVE: interpret only the explicit scope or PR/head authorized by the owner; never infer authorization for unrelated changes.
