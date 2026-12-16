# F01 · Dakota County townhome feasibility

[Approved pilot #29](https://github.com/sergeiblynskikh-beep/real-estate-appreciation/issues/29) · 2026-12-16 · Agent-run public search and parcel audit. Proposed for acceptance.

**Use the county data to find potential comparisons for manual review. Keep five- and ten-year forecasts on hold.** The county snapshot provides useful building details but retains only one improved sale field per parcel. A later sale can displace the earlier observation needed to measure appreciation. No prediction or ranking was performed.

## State sales records

The [Minnesota eCRV search](https://ecrvsearch.revenue.mn.gov/openCustomSearch) returned a maximum-records warning for the full 2015 county query. For consistency the pilot used January 1–31 in each anchor year, all Dakota jurisdictions, completed residential townhouse filings, with and without the county recommendation for the state study. These county counts test access. They precede ZIP and unit verification and cannot be extrapolated to full years.

| January | Completed | Recommended | Difference |
|---|---:|---:|---:|
| 2015 | 88 | 58 | 30 |
| 2020 | 109 | 97 | 12 |
| 2025 | 101 | 90 | 11 |
| Total | 298 | 245 | 53 |

Manual checks of the first recommended result in each window found three distinct final parcels inside the footprint, each with a price, deed or contract date, submission timestamp, legal description and one final parcel. None indicated new construction, related parties or distress. One split or combination response was unclear. On all three, parcel and price checks agreed with the county snapshot, but one date differed by exactly a year. Exclude disputed dates until resolved. Submission does not establish when a buyer could see a record.

Completed parcel searches recovered the original ID for all three. One also recovered a recommended earlier transfer with the same final parcel and legal unit description, 79 calendar months apart. The later record's prior use was condominium and its planned use was townhouse. This demonstrates linkage and a classification conflict. Neither same-unit linkage nor a tax code alone confirms attached physical form. The other two searches returned only the sampled filing. This tiny convenience sample establishes no resale rate or exact 60- or 120-month pairs.

## County parcel snapshot

[Dakota County GIS terms](https://dakotacountymn.gov/residents/home-property/gis-data) and [public Tax Parcels layer 9](https://gis2.co.dakota.mn.us/arcgis/rest/services/AGOL/DC_OL_DCPIAdvanced/MapServer/9). County data are provided as is for reference. Update fields indicated December 2, 2026. Public API counts before and after extraction agreed with 32,273 unique parcel keys carrying either townhouse label. No owner names or street addresses were requested from the county API.

- Using the existing 155-ZCTA rule reconstructed from the [2025 Census Gazetteer](D01_SOURCE_MANIFEST.md), 31,827 property ZIPs matched, 179 were outside and 267 were missing. ZIP matching approximates geographic membership. The downloaded Gazetteer edition was checked for 155 keys, without verifying byte identity against the private baseline.
- 30,447 matched both dwelling and use labels. Another 61 matched dwelling only and 1,319 use only. Among the dual matches, construction year, style and finished area were populated on all. Positive bed and bath fields each covered 30,441, garage area 30,289. Bath totals do not establish full bathrooms. These are current attributes. Historical changes, renovations, end placement and association dues, reserves and assessments remain unverified. The tax assessment field cannot substitute for HOA records.
- 6,778 lacked a sale date, 8,062 predated 2015 and 1,316 followed 2025. The remaining 14,291 had a positive sale value and date in 2015–2025. The diagnostic required a valid plat, construction before sale year and no multi-building flag, dropping potential bundles with the same plat, sale day and amount. These conservative filters removed 45 rows and cannot establish market qualification.

## Potential prior sales

For each of the 14,246 remaining parcels across 756 plats, count other parcels with a retained sale on the same plat in the preceding 12 calendar months, excluding the subject day. Include 2014 only for lookback. The plat ID matched the parcel prefix throughout the extract. A plat may cross association boundaries or represent only part of a development. The exercise uses current classifications and misses overwritten sales. The counts measure candidate availability, **not verified comparables**.

| Year | Dated | No candidates | 1–2 | 3+ |
|---|---:|---:|---:|---:|
| 2015 | 838 | 218 | 342 | 273 |
| 2016 | 1,047 | 192 | 374 | 475 |
| 2017 | 1,167 | 183 | 385 | 594 |
| 2018 | 1,218 | 179 | 405 | 631 |
| 2019 | 1,356 | 203 | 463 | 680 |
| 2020 | 1,444 | 184 | 446 | 809 |
| 2021 | 1,737 | 190 | 461 | 1,080 |
| 2022 | 1,405 | 158 | 379 | 868 |
| 2023 | 1,270 | 201 | 414 | 654 |
| 2024 | 1,384 | 220 | 451 | 713 |
| 2025 | 1,425 | 189 | 460 | 772 |
| Total | 14,291 | 2,117 | 4,580 | 7,549 |

**53.0%** had at least three potential prior sales. Availability of verified same-development comparables remains unknown. Do not infer trends in annual sales from this table.

By December 2025, 7,036 retained dates were early enough for five years of follow-up and 833 for ten years. Later dates are right-censored at the respective horizons. The snapshot selects surviving sale records, so these counts cannot form unbiased entry cohorts. Missing repeat sales cannot be treated as zero growth. Even full 2015–2025 history spans just one non-overlapping decade.

## Reproduction and next decision

Run from the repository root with Python, pandas and NumPy. Use a fresh private folder and the 2025 national ZCTA ZIP archive. Omit the fetch flag to reuse the saved county file. The live service can change. The manual search checks are separate.

```sh
python src/townhome_profile.py local/f01 local/2025_Gaz_zcta_national.zip --fetch
python -m unittest discover -s tests -p test_townhome_profile.py
```

No public bulk export was evident in the results grid. The [state weekly extract](https://www.revenue.state.mn.us/electronic-certificate-real-estate-value-ecrv) requires a request and excludes county-added fields. Historical access, final identifiers, qualification and permitted use need confirmation before relying on it. Seek a complete transaction file with those fields and development evidence before designing a validation study. No outreach, paid access or additional study is authorized here.
