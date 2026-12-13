# D01 — Preliminary source feasibility, 2026-12-13

Status: documentary comparison and owner-run local profiling completed through notebook Step 12. Exact-label, feature and chronological feasibility pending. No final source or design accepted; no modeling performed.

## Source comparison (official documentation inspected 2026-12-13)

| Source | Geography / measure | History and suitability | Access / use |
|---|---|---|---|
| FHFA annual developmental ZIP5 HPI | Five-digit ZIP, annual all-transactions, repeat-mortgage-based single-family price index; not seasonally adjusted; not a townhouse-specific price | Original research covers 1975–2015; owner-run workbook profiling reports 1975–2025 and 19,024 ZIPs. Individual series may start later or have gaps. Best candidate for 10-year temporal validation. | Official workbook downloaded by owner; assistant runtime download failed. FHFA policy includes attribution/disclaimer requirements; no raw data redistribution proposed. |
| Zillow ZHVI | ZIP monthly typical dollar value; all homes, SFR, condo/co-op; condo/co-op includes apartments and townhouses | Historical series can extend to 2000; exact ZIP/category coverage unverified. Revised entire series in 2023; limited independent decade-long holdouts if using only history from 2000. | Research download page available. Aggregate analysis terms exist; dataset-specific reuse/publication rights not cleared. |
| Redfin Housing Market Tracker | ZIP monthly rolling 3-month measures; price, sales, inventory, days on market; residential categories include townhouse; verify property-type/geography cross-product in actual export | Rich recent market information; exact historical start for this export not verified. Do not confuse investor purchase data (2000 onward) with tracker history. Median sale price is sensitive to mix of properties sold. | Download hub explicitly limits use to noncommercial purposes with attribution. No redistribution assumed. |

### References
- FHFA dataset list: https://www.fhfa.gov/data/house-price-index
- Official ZIP5 workbook linked there: https://www.fhfa.gov/hpi/download/annual/hpi_at_zip5.xlsx
- FHFA FAQ: https://www.fhfa.gov/faqs/hpi
- Original index research: https://www.fhfa.gov/research/papers/wp1601?redirect=
- FHFA policy: https://www.fhfa.gov/about/fhfa-policies/website-privacy-policy
- Zillow: https://www.zillow.com/research/data/ ; https://www.zillow.com/research/zhvi-methodology/ ; https://www.zillow.com/corporate/terms-of-use/
- Zillow historical national example (not ZIP proof): https://alfred.stlouisfed.org/release?rid=503
- Redfin: https://www.redfin.com/news/data-center/downloads/ ; https://www.redfin.com/news/data-center/methodology/

## Proposed primary candidate — not approved
FHFA annual ZIP5 HPI. Real market-level price index, not actual individual townhouse prices. One row per eligible ZIP and historical origin year; target = 100*(HPI[t+10]/HPI[t]-1). Candidate features: past 1-, 3-, 5-year appreciation; past annual growth volatility; no raw HPI level comparison across differently normalized ZIP series. Initially add geographic distance predictors; assess approved economic sources as a separate augmentation. Use exact year joins and positive finite values; preserve leading-zero ZIPs. A common baseline could be the mean of past matured training labels, plus prior five-year annualized growth extrapolated ten years. Compare linear regression and/or a shallow decision tree later.

## Time feasibility (illustrative only)
If usable series begin in 1975 and end in 2025, candidate origin dates with 5-year lookback and 10-year forward label are 1980–2015. For a 2005 test origin, use training labels ending before 2005 (e.g. training origins through 1994, allowing a one-year publication lag); test outcomes end in 2015. For a final locked 2015 test origin, training origins through 2004 have outcomes ending by 2014; test outcomes end in 2025. Tune only using earlier matured rolling-origin folds, not final test outcomes. Evaluate separately by origin, including Minnesota coverage, MAE/RMSE/R² and rank correlation if feasible. These examples depend on actual data coverage, historical publication dates and sample counts. Decade windows overlap across annual origins and nearby ZIPs are correlated; report limitations and avoid claiming independent rows. Latest revised data represent a retrospective pseudo-out-of-sample study, not a fully vintage-correct forecast.

## Empirical evidence — owner-run notebook, 2026-12-13

Evidence provenance: owner supplied notebook outputs in conversation. Raw workbook, archive and notebook have not been independently inspected or rerun by assistant. Local source access blocker resolved for owner; no raw data or personal filesystem paths published here.

- FHFA annual ZIP5 workbook, sheet ZIP5, updated 2026-03-31, all-transactions NSA developmental series, header=5, six columns: ZIP, year, annual change, HPI, HPI 1990 base, HPI 2000 base. Source workbook ~37.91 MiB. A local CSV cache may be used; original retained.
- National profile: 689,533 rows; 19,024 ZIPs; 1975–2025; missing ZIP/year 0; duplicates 0 (including ZIP-year). Missing HPI 19,368 (2.81%); missing annual change 45,813 (6.64%); missing 1990 base 282,468 (40.97%); missing 2000 base 100,070 (14.51%). Use primary HPI, not normalized alternative levels.
- Census 2025 Gazetteer ZCTA: https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.2025.html ; 2025_Gaz_zcta_national.zip, pipe delimiter (tab import corrected). 33,791 rows and distinct ZCTAs; no duplicate ZIPs or missing latitude/longitude/ZIP; coordinates numeric; ZIP strings. Representative points are not historical ZIP boundaries.
- Geography: Haversine with radius 3958.76 miles, Minneapolis reference (44.9778,-93.2650), St. Paul reference (44.9490,-93.0930); minimum distance <=30 miles; Minnesota ZIP prefixes 550–567 as preliminary state proxy; validate state assignment if needed. Inner merge on five-character ZIP, many-to-one. Scope is all matching local ZIPs, not a restricted shortlist. Scatter plot reviewed visually by owner/assistant in conversation.
- Local HPI: 6,370 rows, 145 matched ZIPs, 1975–2025, missing HPI 30 (0.47%), positive HPI 6,340. Three sample ZIP checks showed uninterrupted valid annual coverage (47–51 records); individual personal selection criteria omitted. The geographically eligible ZCTA count before HPI join was not supplied. Valid-positive and finite checks to be rerun in Step 13.
- Structural/local coverage checks passed on reported evidence. Raw local row count exceeds 500, but labeled and feature-complete modeling counts are not yet known. No target computation or model metrics received.

## Approved scope and pending gates
- Owner approved four sources for feasibility: FHFA, Census Gazetteer, Census ZIP Business Patterns (https://www.census.gov/programs-surveys/cbp/data/datasets.html), FRED 30-year mortgage rate (https://fred.stlouisfed.org/series/MORTGAGE30US). Later two not downloaded/profiled; availability and release lags must be assessed, including common eligible temporal folds. No other sources approved for modeling.
- Preserve all available observations through 2025. Latest possible completed ten-year origin is 2015; later records may supply predictors for final forecast, not known ten-year labels. Keep chronological matured-label constraints and separately assess predictor release timing; a 2025 HPI origin published in 2026 is not a 2026–2036 forecast. All eligible local ZIPs considered for training and forecasts.
- NEXT: Step 13 filter positive finite HPI; Step 14 exact ZIP/year ten-year self-join (no row-offset approximation); Step 15 count labels by origin; Step 16 count preliminary matured training labels and test labels at 2000, 2004, 2015 (strict prior-year outcome buffer, not final validation design). Then construct exact prior-year features and verify feature-complete counts, local coverage and economic-source feasibility; confirm source/validation design with owner. Revised FHFA series and current ZCTA geography limit as-of historical interpretation.
- No D02 or modeling until D01 acceptance. FHFA notice to retain: “This product uses FHFA data but is neither endorsed nor certified by FHFA.”
