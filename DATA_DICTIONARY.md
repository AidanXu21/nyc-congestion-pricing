# Guide to the public results

These 14 CSV files contain 356 aggregate rows. The [source catalog](DATA_SOURCES.md) identifies the original data providers. The [export script](scripts/export_results.py) shows every selected column, rename and calculation. The input names below are relative to the completed analysis’s `data/processed/` directory. The release includes the public summaries under `results/`.

## How to compare two periods

- Unless a table names a different period, **pre** means February–May 2024 and **post** means February–May 2025. January 2025 includes four dates before tolling began on January 5.
- `pre_total` and `post_total` count trips over each period. Divide by `pre_days` and `post_days` to obtain `pre_daily` and `post_daily`. Full calendar comparisons include 121 days in 2024 and 120 in 2025. Tables that restrict the dates indicate their own denominators.
- `change_pct` equals `100 × (post_daily / pre_daily − 1)` for a comparison of daily rates. Percentage fields use **7.55 for 7.55%**. The suffix `_pp` indicates a difference in percentage points. A blank is an unavailable or suppressed value. A zero is a reported value.
- `pre_year` and `post_year` identify the earlier and later years where multiple pairs appear. A 2023–2024 comparison is wholly before the policy. Dates use year-month-day order. The CSV files preserve up to 15 significant digits for checks, while the report rounds for readability.

## Roadway activity

### [Daily vehicle entries](results/roadway_daily.csv) · 147 rows

One row per `date` from January 5 through May 31, 2025. `crz_entries` counts entries to the Congestion Relief Zone (CRZ). `excluded_roadway_entries` counts entries to the excluded roads. Their sum is `cbd_entries`, the combined central business district (CBD) measure used for the historical comparison. One vehicle may generate multiple entry events. These counts do not measure toll payments.

**Input** — `mta_crz_entries/mta_crz_daily_total_2025-01-05_to_2025-05-31.csv`. All four fields retain their original names.

### [January weekday benchmark](results/roadway_benchmark.csv) · 1 row

`start` and `end` bound the `days` observed weekdays, January 6–10. `baseline_daily` is the MTA’s adjusted historical January weekday benchmark based on 2022–2024. `observed_daily` is the mean of the combined daily CBD counts above. `change_pct` uses the historical benchmark as the denominator and retains the source comparison’s six decimal places.

**Input** — `mta_crz_entries/mta_cbd_historical_entry_comparison_2025-01-05_to_2025-05-31.csv`. The exported fields come from `actual_start`, `actual_end`, `denominator_days`, `historical_avg_daily_cbd_entries`, `actual_avg_daily_cbd_entries` and `percent_change_from_baseline` in that order.

### [Vehicle miles traveled](results/vmt.csv) · 36 rows

Each `area` (CRZ or ER for excluded roadways) has three series. `daily_vmt_agps` and `daily_vmt_cvd` are separate estimates of miles per day. `indexed_average_vmt` is the publisher’s index, with January 2024 set to 100. For that series, read `pre_daily` and `post_daily` as index levels. The `unit` column distinguishes the two scales.

`period` uses 01–05 for months and `feb_may` for the four-month summary. For each year, multiply each included monthly level by that month’s number of days, add the products and divide by the total days. Compare these two weighted levels. Do not add the summary to its monthly components.

**Input** — `mta_crz_entries/mta_cbd_vmt_matched_2024_vs_2025_jan_to_may.parquet`. The script uses `area`, `series`, `unit`, `month`, `value_2024`, `value_2025`, `percent_change` and `include_in_primary`.

## Taxi and for-hire vehicle trips

The four `service` values are `yellow` (Yellow taxi), `green` (Green taxi), `fhvhv` (high-volume for-hire vehicle) and `fhv` (traditional for-hire vehicle). Where present, `all_services` already combines those four. To reproduce it, sum trip counts across the four service rows and divide once by the common number of days in each period.

### [TLC cleaning coverage](results/taxi_cleaning.csv) · 60 rows

Each `service`, `year` and `month` identifies one January–May input file in 2023, 2024 or 2025. `raw_rows` covers all original trips, including directions outside this study. `zone_rejections` counts rows removed at the zone-ID validation steps. Other cleaning steps also remove records. `kept_rows` is the primary sample retained after all filters. For any collection of months, compute `retained_pct` as 100 times total kept rows divided by total raw rows.

**Input** — `tlc_cleaning_audit.csv`. The script checks `verification_status`, adds `removed_by_zone_ids_present_and_integral` and `removed_by_zone_ids_in_lookup`, and takes `primary_kept_rows` as kept rows.

### [Official MTA trips entering the CBD](results/taxi_official.csv) · 5 rows

Monthly MTA passenger-trip aggregates classified as *Entering CBD* for the full February–May calendar. The four services come from the published comparison. The export calculates the combined row.

**Input** — `taxi_analysis/official_mta_entering_cbd_feb_may_comparison.csv`. The fields are `service`, each year’s `feb_may_YYYY_calendar_days`, `feb_may_YYYY_total_trips`, `feb_may_YYYY_average_daily_trips` and `percent_daily_change`.

### [Cleaned TLC trips on the same calendar](results/taxi_calendar.csv) · 5 rows

Same calendar and columns as the official table. Here the Taxi and Limousine Commission (TLC) records must survive cleaning and have a pickup outside and a drop-off inside the MTA taxi-zone list. Arrival date uses drop-off time. Comparing this table with the official one holds dates fixed. The figures alone cannot isolate which processing rules account for the difference.

**Input** — `taxi_analysis/primary_matched_monthly_summary.csv`. Filter `endpoint_relation` to `entering_by_endpoints`, then sum `trip_count` and `calendar_days` by `service` and `primary_matched_monthly_period` across `month` 2 through 5.

### [Cleaned TLC trips in complete weeks](results/taxi_balanced.csv) · 5 rows

The same endpoint rule applies to 16 complete weeks per year, February 5–May 26, 2024 and February 3–May 25, 2025. Each period contains 112 days. `low_pct` and `high_pct` bound a descriptive 95% interval for the raw change using 10,000 paired-week bootstrap draws. `adjusted_pct` converts the post coefficient from a regression of log(trips + 1) using `100 × (exp(coefficient) − 1)`. The regression controls for day of week, month and federal holidays. `adjusted_low_pct` and `adjusted_high_pct` bound the corresponding 95% interval with uncertainty clustered by calendar week.

**Inputs** — `taxi_analysis/tlc_prepost_descriptive_estimates.csv` and `taxi_analysis/tlc_prepost_adjusted_models.csv`. The script matches `analysis_group`, dates, input fingerprint and daily means. It uses the pre/post day counts, total trips and mean daily trips, `percent_difference` and `adjusted_percent_association` with their lower and upper 95% bounds.

### [Destination-zone comparison checks](results/taxi_zone_sensitivity.csv) · 12 rows

Four services crossed with three comparison areas (`control_set`). `control_zones` and `treated_zones` count the zones in each group. This model covers **all drop-offs in the selected destinations**, including trips that began inside the CBD. It uses Poisson pseudo-maximum likelihood with zone and date fixed effects and zone-clustered uncertainty.

`estimate_pct` is the relative change for 2024–2025. `low_pct` and `high_pct` bound its model-based 95% interval. `placebo_pct`, `placebo_low_pct` and `placebo_high_pct` repeat the exercise for 2023–2024. `placebo_excludes_zero` flags a pre-policy interval entirely above or below zero. These checks assess the credibility of the comparisons. The intervals lack a multiple-testing adjustment.

**Input** — `taxi_analysis/tlc_zone_panel_control_set_sensitivity.csv`. Key fields retain their original names. The numerical fields use `percent_association`, `percent_ci_95_lower`, `percent_ci_95_upper`, the corresponding `placebo_` fields and `placebo_interval_excludes_zero`.

## Inbound subway estimates

### [Monthly estimated trips](results/subway_monthly.csv) · 20 rows

One row for each `year` and `month` from January through May, 2022–2025. `total` sums estimated trips across boarding boroughs for origins outside the CBD and inferred destinations inside the 65-complex CBD set. The source averages have already been weighted by the number of each weekday in that month. `daily` divides the monthly estimate by calendar `days`. Fractional values reflect estimation. No individual exits are observed.

**Input** — `subway/subway_od_inbound_cbd_by_origin_borough_month.csv`. Sum `estimated_monthly_inbound` by year and month and take the shared `days_in_month` once per month.

### [Matched February–May comparisons](results/subway_comparisons.csv) · 3 rows

Two pre-policy comparisons and the main 2024–2025 comparison. To check either year, sum the monthly totals for February through May and divide by the sum of days over the same months. The MTA product supplies no sampling variance for these cells.

**Input** — `subway/subway_od_inbound_cbd_matched_summary.csv`. The original `baseline_` and `comparison_` columns identify the year, calendar days, estimated inbound trips and average inbound day. `change_pct` comes from `percent_change_average_inbound_day`.

## Origin areas, payment categories and regional context

### [Origin-area income groups](results/income.csv) · 13 rows

`mode` distinguishes pooled Taxi/FHV from subway origin–destination (OD) travel. `group` is the assigned income band of the pickup zone or boarding area. The 2019–2023 American Community Survey household distribution sets three cutoffs in 2023 dollars, **$33,876.67**, **$80,006.78** and **$155,886.35**. Q1 through Q4 run from lower to higher area income. The quartiles need not contain equal numbers of trips or neighborhoods. Special, airport, outside-city and unclassified origins remain distinct where applicable. The classification does not identify the income or residence of a traveler.

Taxi/FHV uses 120 matched dates per year, omitting February 29, 2024. The subway uses all 121 and 120 calendar days. Include special groups when reconstructing each mode’s daily total. Blank changes flag fewer than 25 baseline trips per day. Taxi/FHV `low_pct` and `high_pct` give descriptive 95% intervals from 1,000 paired circular seven-day block resamples. Blank subway intervals reflect unavailable variance.

**Input** — `equity/origin_income_comparable_changes_long.parquet`. The export keeps the primary `income_group` dimension for `all_services` and `subway`. The group comes from `origin_income_group`. Levels come from `pre_level` and `post_level`, with `percent_change`, `interval_low` and `interval_high`. The cutoffs are recorded in `equity/income_group_thresholds.json`.

### [Sensitivity of the income ordering](results/income_sensitivity.csv) · 13 rows

Each `variant` changes a classification rule for one `mode`. These alternatives cover the tract-income cutoffs, treatment of high margins of error (MOE), airport and unknown origins, aggregation of tract scores and an 800-meter station catchment. Rank 1 means the largest percentage increase. Each `Q1_rank_shift` through `Q4_rank_shift` is the alternative rank minus the primary rank. A shift of +3 means a move from first to fourth. `rho` is the Spearman rank correlation with the primary ordering.

**Input** — `equity/origin_income_geography_sensitivity_ordering.csv`. The script selects `all_services` and `subway_od` and retains `mode`, `sensitivity_variant`, the four rank shifts and `spearman_rank_correlation`.

### [Fair Fares and other paid entries](results/fair_fares.csv) · 24 rows

Each year pair covers February–May for two station groups and six fare categories. `group` distinguishes 65 CBD station complexes from 65 matched slots that reuse five non-CBD Manhattan complexes. `category` identifies the payment group. Daily levels count paid entries **where trips begin**. `pre_share_pct` and `post_share_pct` divide that category’s pooled entries by all paid entries in the same group and period, multiplied by 100. `share_change_pp` subtracts the earlier share from the later share. Fair Fares measures payment-category use. It cannot identify ridership by income or program enrollment.

**Input** — `equity/fair_fares_program_usage_comparisons.csv`. Fields include `comparison_group`, `broad_fare_category`, the years, pre/post `mean_daily_entries`, `percent_change`, pre/post `share_of_all_paid_pct` and `share_change_percentage_points`. The match list comes from `subway/subway_fair_fares_matched_non_cbd_controls.csv`.

### [Regional ridership](results/regional_transit.csv) · 12 rows

`operator` and `mode` identify the service for each complete February–May comparison. Daily levels cover the operator’s reported service area. A trip in this table may never reach the CBD. Do not add these values to the inbound subway or paid-entry estimates.

**Input** — `transit/regional_transit_feb_may_summary_2024_2025.csv`. The export keeps `complete_pair` rows and reads `transit_operator`, `mode`, `period_mean_daily_ridership_2024`, `period_mean_daily_ridership_2025` and `period_mean_daily_percent_change`.

## Rebuilding the tables

After completing the notebooks as described in the [reproduction guide](REPRODUCIBILITY.md), run the command below from the repository root. It writes to a separate directory so the published tables remain available for comparison.

```sh
python scripts/export_results.py . --output outputs/rebuilt-results
```

If the completed project lives elsewhere, replace the positional dot with its root directory. The script requires pandas and a Parquet reader. It checks coverage before writing. A change in source coverage calls for review before updating a public snapshot.
