# D01 — Preliminary source feasibility, 2026-12-13

Status: documentary comparison completed; empirical feasibility BLOCKED. No source or design accepted, no modeling performed.

## Source comparison (official documentation inspected 2026-12-13)

| Source | Geography / measure | History and suitability | Access / use |
|---|---|---|---|
| FHFA annual developmental ZIP5 HPI | Five-digit ZIP, annual all-transactions, repeat-mortgage-based single-family price index; not seasonally adjusted; not a townhouse-specific price | Original research covers 1975–2015; a later third-party description reports 1975–2025 and 19,024 ZIPs, not independently verified. Individual series may start later or have gaps. Best candidate for 10-year temporal validation. | Official workbook link found; local download failed. FHFA policy includes attribution/disclaimer requirements; no raw data redistribution proposed. |
| Zillow ZHVI | ZIP monthly typical dollar value; all homes, SFR, condo/co-op; condo/co-op includes apartments and townhouses | Historical series can extend to 2000; exact ZIP/category coverage unverified. Revised entire series in 2023; limited independent decade-long holdouts if using only history from 2000. | Research download page available. Aggregate analysis terms exist; dataset-specific reuse/publication rights not cleared. |
| Redfin Housing Market Tracker | ZIP monthly rolling 3-month measures; price, sales, inventory, days on market; residential categories include townhouse; verify property-type/geography cross-product in actual export | Rich recent market information; exact historical start for this export not verified. Do not confuse investor purchase data (2000 onward) with tracker history. Median sale price is sensitive to mix of properties sold. | Download hub explicitly limits use to noncommercial purposes with attribution. No redistribution assumed. |

### References
- FHFA dataset list: https://www.fhfa.gov/data/house-price-index
- Official ZIP5 workbook linked there: https://www.fhfa.gov/hpi/download/annual/hpi_at_zip5.xlsx
- FHFA FAQ: https://www.fhfa.gov/faqs/hpi
- Original index research: https://www.fhfa.gov/research/papers/wp1601?redirect=
- FHFA policy: https://www.fhfa.gov/about/fhfa-policies/website-privacy-policy
- Secondary reported 2025 coverage (not verified): https://www.siliconvalleyrealestate.com/silicon-valley-home-price-index-by-zip-code (not used as empirical evidence).
- Zillow: https://www.zillow.com/research/data/ ; https://www.zillow.com/research/zhvi-methodology/ ; https://www.zillow.com/corporate/terms-of-use/
- Zillow historical national example (not ZIP proof): https://alfred.stlouisfed.org/release?rid=503
- Redfin: https://www.redfin.com/news/data-center/downloads/ ; https://www.redfin.com/news/data-center/methodology/

## Proposed primary candidate — not approved
FHFA annual ZIP5 HPI. Real market-level price index, not actual individual townhouse prices. One row per eligible ZIP and historical origin year; target = 100*(HPI[t+10]/HPI[t]-1). Candidate features: past 1-, 3-, 5-year appreciation; past annual growth volatility; no raw HPI level comparison across differently normalized ZIP series. No external features initially. Use exact year joins and positive finite values; preserve leading-zero ZIPs. A common baseline could be the mean of past matured training labels, plus prior five-year annualized growth extrapolated ten years. Compare linear regression and/or a shallow decision tree later.

## Time feasibility (illustrative only)
If usable series begin in 1975 and end in 2025, candidate origin dates with 5-year lookback and 10-year forward label are 1980–2015. For a 2005 test origin, use training labels ending before 2005 (e.g. training origins through 1994, allowing a one-year publication lag); test outcomes end in 2015. For a final locked 2015 test origin, training origins through 2004 have outcomes ending by 2014; test outcomes end in 2025. Tune only using earlier matured rolling-origin folds, not final test outcomes. Evaluate separately by origin, including Minnesota coverage, MAE/RMSE/R² and rank correlation if feasible. These examples depend on actual data coverage, historical publication dates and sample counts. Decade windows overlap across annual origins and nearby ZIPs are correlated; report limitations and avoid claiming independent rows. Latest revised data represent a retrospective pseudo-out-of-sample study, not a fully vintage-correct forecast.

## Empirical gate: BLOCKED
- Official XLSX link located, but browsing tool could not access file bytes.
- Local curl download attempt returned exit code 6 (could not resolve www.fhfa.gov). Separate download attempt failed. No workbook inspected.
- Not verified: actual workbook vintage, columns/sheets, year range, distinct ZIP count, usable row count >=500, duplicates/missingness, MN ZIP coverage, feasible holdout counts, exact release lag. No empirical metrics or dataset acceptance.
- Next: owner can download workbook from official link and supply it privately in chat or run profiling locally. Do not commit workbook, addresses, or personal criteria to public repo. Profile locally then record permitted aggregate evidence. No D02 implementation before D01 acceptance.
- FHFA notice to retain when using data: “This product uses FHFA data but is neither endorsed nor certified by FHFA.”
