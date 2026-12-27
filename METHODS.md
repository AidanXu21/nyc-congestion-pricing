# Methods and limits

This companion to the [report](REPORT.md) explains which records enter each estimate and which comparisons the evidence supports. The [data dictionary](DATA_DICTIONARY.md) traces the aggregate files to their source tables. The [source catalog](DATA_SOURCES.md) links to the publishers.

## Dates, rates and denominators

The main question concerns changes in travel into and within Manhattan’s central business district (CBD) during the first four complete calendar months following January 5, 2025. A seasonal comparison can still reflect differences in weather, employment, service, weekday composition and the recovery of travel.

| Comparison | Earlier window | Later window | Denominator |
|---|---|---|---|
| Official taxi, same-date TLC, subway, regional transit, paid entries and mileage | Feb 1–May 31, 2024 | Feb 1–May 31, 2025 | 121 and 120 days |
| Taxi origin-area analysis | Same dates with Feb 29 removed | Feb 1–May 31, 2025 | 120 each |
| Complete weeks, TLC | Feb 5–May 26, 2024 | Feb 3–May 25, 2025 | 112 each |
| Zone-model pre-policy check | Feb 6–May 28, 2023 | Feb 5–May 26, 2024 | 112 each |
| Detector monitoring | No earlier detector period | Jan 5–May 31, 2025 | 147 days |
| Detector benchmark | January weekday estimate based on 2022–24 | Jan 6–10, 2025 | Five observed weekdays |

For count data, divide a period’s total by its days. For a monthly daily-average measure, weight each month by calendar days before pooling it. Percentage change is **100 × (later daily rate / earlier daily rate − 1)**. Compute it before rounding. A change in a share, expressed in percentage points, is the later percentage minus the earlier one.

For example, February–May subway totals were 95,754,083.604 and 102,136,924.551 estimated trips. Dividing by 121 and 120 gives 791,356.06 and 851,141.04 trips per day. The rate change is 7.55%. The fractional totals come from weighting published estimates.

## From a trip record to an inbound count

[Notebook 01](notebooks/01_download_data.ipynb) obtains 60 monthly TLC files. [Notebook 02](notebooks/02_clean_taxi_data.ipynb) checks time fields, pickup month, positive duration up to 180 minutes, usable location identifiers and service-specific distance and payment fields. Where applicable it imposes a 100-mile cap and screens voided trips and negative amounts. It retains special zone codes for audit. The [monthly retention table](results/taxi_cleaning.csv) covers all directions before the inbound selection. Missing locations can select a very different subset of traditional for-hire trips.

[Notebook 03](notebooks/03_define_crz_zones.ipynb) uses official MTA membership, with polygons and a geofence for checks. An observed pickup outside and drop-off inside the 38-zone set defines an inbound trip. Unknown endpoints are tracked separately. The data cannot capture a through-trip from its two outside endpoints or identify the precise moment a vehicle crosses the boundary.

[Notebook 04](notebooks/04_taxi_analysis.ipynb) separately obtains the MTA’s published Entering CBD monthly series. Summing service counts once and dividing by common exposure yields the combined rate. The report compares that series against the cleaned endpoints on identical dates, then compares two complete 16-week blocks. The different samples answer distinct questions. Service-specific source gaps are observable, while their exact causes remain uncertain.

### Model and uncertainty checks

- **Complete weeks.** Resample the 16 pairs of calendar weeks with replacement 10,000 times. This preserves daily variation within each sampled week. The adjusted model regresses the natural log of one plus the daily trip count on the later-period indicator, weekday, month and federal-holiday indicators. The reported transformation is 100 × (exp(coefficient) − 1), applied to the count-plus-one scale. Uncertainty is clustered across 32 calendar weeks.
- **Destination zones.** A Poisson model fitted by pseudo-maximum likelihood uses zone and date fixed effects and a term for a designated zone in the later season. The outcome includes all drop-offs. The intervals cluster observations by destination zone and have no multiple-testing adjustment. The two seasonal blocks exclude the intervening months. A weekly plot of those blocks cannot trace an immediate launch response.
- **Comparison choice.** The five primary comparison zones lie north of the district and away from its immediate boundary. Alternatives use five boundary zones or eleven northern zones. Diversion could reach the comparison areas. The pre-policy checks compare 2023 with 2024, when neither season included tolling. Earlier differences and control-set sensitivity undermine a causal interpretation.
- **Income groups.** For TLC rates by origin, the analysis uses 1,000 paired circular seven-day block resamples on the matched date series. The displayed percentages and percentage intervals are suppressed below 25 baseline trips per day. This rule applies to the origin analysis. Missing intervals in the subway series reflect unavailable sampling variance.

## Roadway, subway and station measures

[Notebook 05](notebooks/05_mta_crz_entries.ipynb) adds CRZ and excluded-roadway entry events when calculating combined CBD counts. It uses the historical weekday benchmark solely for the matched January week. The vehicle-miles series estimates distance driven separately for each road area. The publisher normalizes the two models to January 2024 and averages their indices. A change in this index differs from a simple average of percentage changes.

[Notebook 06](notebooks/06_subway_analysis.ipynb) uses the same official CBD complex list across all four subway origin–destination years. For each month it multiplies each estimated hourly weekday cell by the number of occurrences of that weekday before summing. Subway hours describe departure at the boarding station. The detailed TLC time series uses drop-off as a proxy for arrival. The published taxi-zone and hourly tables are separate, so they cannot support joint income-by-hour claims.

The fare-category comparison matches 65 CBD complexes with replacement to non-CBD Manhattan complexes using location and 2024 volume. Only five distinct comparison complexes are selected. Each receives weight according to its frequency among the matches. Totals pool the matched months before computing shares. MetroCard and OMNY categories can shift as payment methods change. These taps measure paid entries at origins and contain no destinations. Reported regional mode totals cover the full service areas.

## Assigning an income group to a place

[Notebook 07](notebooks/07_equity_analysis.ipynb) interpolates the 25th, 50th and 75th percentiles within the five boroughs’ pooled ACS household income bins. The resulting thresholds are **$33,876.67, $80,006.78 and $155,886.35** in 2023 dollars.

- **Taxi pickup zones.** Allocate tract household counts by the area of overlap, then estimate a median from each zone’s allocated household distribution. This assumes uniform household density within the allocated tract area. Airport, outside-city, unknown and low-household or nonresidential areas have separate labels. The low-household cutoff is 250.
- **Subway boarding areas.** Use the tract containing the complex point, allowing a boundary fallback within 100 meters. A separate test uses an 800-meter straight-line catchment. The catchment approximates access territory and cannot determine where riders live.
- **Sensitivity.** Alternatives change cutoffs, tract weighting, treatment of special areas, high-margin-of-error exclusions or station geography. Rank 1 means the largest percentage increase. A positive shift means movement to a lower position. These tests describe sensitivity to classification choices, independently of sampling uncertainty.

The project cannot measure household toll payments, exemption status, household resources, access to employment or the value of travel-time changes. Observed changes by place cannot resolve the distribution of policy benefits.

## Scope of this release

The five publication figures are drawn from the compact result tables. The notebooks contain additional diagnostics and can produce the wider analytical figure set during a rebuild. The release focuses on January–May observations through **2025**. Retrieval and preparation dates in 2026 do not extend the study period.
