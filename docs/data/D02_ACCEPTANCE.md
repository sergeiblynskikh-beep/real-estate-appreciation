# D02 — Data preparation acceptance evidence

2026-12-13. Tracks issue #6. D01 accepted at PR #5 merge 6ddb3087f7c7be92148bd17f73da39e007aed406; #3 closed. Owner explicitly requests skipping remaining steps and accepting D02. Acceptance with exceptions, pending exact-head PR merge. All notebook results below are owner-reported local execution, not assistant-run tests. No notebook or raw source bytes inspected by assistant.

## Evidence
| Step | Check | Disposition |
|---|---|---|
| 40.1 | Eight installed package versions recorded | PASS; Python version/OS not shared |
| 40.2 | Original 34-file local SHA-256 baseline created and compared | PASS |
| 40.3–40.4 | FHFA Excel and working data matched 689,533 rows x 6 columns (4,137,198 cells), sorted ZIP-year, missing-value alignment and numerical tolerance 1e-10 | PASS |
| 40.5 | Independent disk CSV load compared to verified working data; 23,344,590 bytes; separate local cache fingerprint baseline | PASS |
| 40.6 | Original and derived files independently rehashed against local manifests | PASS, 35/35 |
| 40.7–41 | Local-only loading review and full clean-kernel run | NOT CONFIRMED; owner waives remaining confirmation |
| 42 | Dataset dimensions, geographic coverage, unique keys, predictor counts, development-fold feasibility and forecast coverage reproduced | PASS as reported; not proof of clean-kernel execution |
| 43.1–43.2 | Exact 1/3/5y housing growth, 5y volatility and positive years | 10/10 PASS |
| 43.3 | Five mortgage features recalculated from valid weekly observations | 10/10 PASS |
| 43.4 | 14 economic features reconstructed from 4,638 cleaned records and matched by ZIP/reference year t-2 | 28/28 PASS |
| 43.5 | Independent geographical distance recalculation | NOT RUN/NOT REPORTED; owner waives |
| 43.6 | Matched chronological folds: training labels end strictly before test origin, no train/test key overlap as checked by dataset indices, development outcomes end before final origin | 18/18 PASS (14 development, 4 final) |

Reported environment: numpy 2.5.2, pandas 3.0.5, matplotlib 3.11.1, seaborn 0.13.2, scikit-learn 1.9.1, openpyxl 3.1.5, requests 2.34.2, ipykernel 7.3.0. Exact Python/OS, full source digests, download timestamps, local notebook save status not independently established. Preserve local source_manifest_baseline.json and cache_manifest_baseline.json and original data; no publication. Reproduction must not silently refresh or overwrite frozen inputs.

## Regression and feature audit
FHFA 6,340 x 53, 145 ZIPs; Zillow 3,851 x 51, 149 ZIPs; geographic universe 155; zero duplicate ZIP-year keys; A/B/C 7/12/26 predictors; 14/14 development folds usable; 2025 complete forecast coverage FHFA 140, Zillow 149 for each configuration. Step 39 target alignment previously passed for both sources. Step 42 did not reassert every complete-case count; earlier counts retained as D01 evidence, not claimed newly verified.
48/52 feature-source checks passed: 5 housing + 5 mortgage + 14 economic features across two datasets = 244,584 cells including missing values; 4 geography checks (20,382 cells) waived. Audits use cleaned source data and intended dates, not independent verification of every original source transformation or historical real-time release.

| Source / horizon | Final origin | Latest training outcome | Matched training rows | Matched test rows |
|---|---:|---:|---:|---:|
| Zillow 5 | 2020 | 2019 | 1410 | 137 |
| FHFA 10 | 2015 | 2014 | 2551 | 140 |
| FHFA 5 | 2020 | 2019 | 1922 | 128 |
| Zillow 1 | 2024 | 2023 | 2516 | 149 |

All final outcomes end in 2025. No model fit, selection, final outcome scoring or forecast. Structural checks are not proof of vintage-correct data or statistical independence.

## Exception disposition and next gate
Owner explicitly waives remaining geography audit and clean-kernel confirmation for D02 acceptance. Local-only loading also remains unconfirmed. These are not passed tests. D02 may close with exceptions only after approved merge verification; no relaxation of AGENTS.md or D01 validation protocol. Recommend clean-kernel run before academic submission (R01), record result or disclose residual limitation; verify geography if discrepancies emerge. No new source, feature, horizon, preprocessing rule or scope authorized. Existing historical vintage, release timing, geography proxy, economic outliers, overlapping outcomes and spatial dependence constraints remain.

A01 next: start with Zillow 5-year primary task. Use development-training-only slices for distributions, missingness, correlations and anomaly review; first fold train origins <=2006, subsequent folds use own maturity cutoff. Avoid protected holdout outcomes or global fitting; retain outliers pending evidence and review. Explore candidate relationships with matured labels in development data only; report sample size and limited origin-year depth. No model fit or holdout scoring before M01 approval. Preserve all existing source/target definitions and approved split protocol. No raw data, personal information or local paths in public repository.
