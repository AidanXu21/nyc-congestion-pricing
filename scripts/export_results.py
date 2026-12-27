"""Make the public, aggregate-only CSVs from a completed notebook run."""
from argparse import ArgumentParser
from calendar import monthrange
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]


def select(frame, *keep, **columns):
    """Explicit allowlist. Keyword arguments are public_name=original_name."""
    return frame[[*keep, *columns.values()]].rename(
        columns={src: dest for dest, src in columns.items()}
    ).copy()


def extract(root):
    data = root / "data" / "processed"
    road = data / "mta_crz_entries"
    taxi = data / "taxi_analysis"
    subway = data / "subway"
    equity = data / "equity"
    tables = {}

    daily = pd.read_csv(road / "mta_crz_daily_total_2025-01-05_to_2025-05-31.csv")
    tables["roadway_daily"] = select(
        daily, "date", "crz_entries", "excluded_roadway_entries", "cbd_entries"
    )
    benchmark = pd.read_csv(
        road / "mta_cbd_historical_entry_comparison_2025-01-05_to_2025-05-31.csv"
    )
    tables["roadway_benchmark"] = select(
        benchmark, start="actual_start", end="actual_end", days="denominator_days",
        baseline_daily="historical_avg_daily_cbd_entries",
        observed_daily="actual_avg_daily_cbd_entries",
        change_pct="percent_change_from_baseline",
    )

    vmt = pd.read_parquet(road / "mta_cbd_vmt_matched_2024_vs_2025_jan_to_may.parquet")
    rows = []
    for key, g in vmt.groupby(["area", "series", "unit"], sort=True):
        if sorted(g.month) != [1, 2, 3, 4, 5]:
            raise ValueError(f"Missing or duplicated VMT month for {key}")
        for row in g.sort_values("month").itertuples():
            rows.append((*key, f"{row.month:02d}", row.value_2024, row.value_2025,
                         row.percent_change))
        # Combine monthly daily levels with each year's own calendar.
        primary = g[g.include_in_primary]
        if sorted(primary.month) != [2, 3, 4, 5]:
            raise ValueError(f"Unexpected primary months for {key}")
        rates = []
        for year in (2024, 2025):
            days = primary.month.map(lambda month: monthrange(year, month)[1])
            rates.append((primary[f"value_{year}"] * days).sum() / days.sum())
        rows.append((*key, "feb_may", *rates, 100 * (rates[1] / rates[0] - 1)))
    tables["vmt"] = pd.DataFrame(
        rows, columns="area series unit period pre_daily post_daily change_pct".split()
    )

    raw = pd.read_csv(data / "tlc_cleaning_audit.csv")
    if not raw.verification_status.eq("passed").all():
        raise ValueError("Unverified cleaning audit")
    raw["zone_rejections"] = (raw.removed_by_zone_ids_present_and_integral
                              + raw.removed_by_zone_ids_in_lookup)
    raw["retained_pct"] = 100 * raw.primary_kept_rows / raw.raw_rows
    audit = select(raw, "service", "year", "month", "raw_rows", "zone_rejections",
                   kept_rows="primary_kept_rows", retained_pct="retained_pct")
    tables["taxi_cleaning"] = audit.sort_values(["service", "year", "month"])

    source = pd.read_csv(taxi / "official_mta_entering_cbd_feb_may_comparison.csv")
    official = select(
        source, "service", pre_days="feb_may_2024_calendar_days",
        post_days="feb_may_2025_calendar_days", pre_total="feb_may_2024_total_trips",
        post_total="feb_may_2025_total_trips", pre_daily="feb_may_2024_average_daily_trips",
        post_daily="feb_may_2025_average_daily_trips", change_pct="percent_daily_change",
    )
    if set(official.service) != {"yellow", "green", "fhv", "fhvhv"} or len(official) != 4:
        raise ValueError("Expected four distinct official services")
    # Calculate one grand total. Days are shared across services.
    combined = {"service": "all_services"}
    for side in ["pre", "post"]:
        days = official[f"{side}_days"].unique().item()
        count = official[f"{side}_total"].sum()
        combined.update({f"{side}_days": days, f"{side}_total": count,
                         f"{side}_daily": count / days})
    combined["change_pct"] = 100 * (combined["post_daily"] / combined["pre_daily"] - 1)
    official.loc[len(official)] = combined
    tables["taxi_official"] = official

    # Use the same dates as the official aggregate to isolate the source difference.
    endpoints = pd.read_csv(taxi / "primary_matched_monthly_summary.csv")
    endpoints = endpoints[endpoints.endpoint_relation == "entering_by_endpoints"]
    monthly_group = endpoints.groupby(["service", "primary_matched_monthly_period"])
    if len(monthly_group) != 8 or not all(
        sorted(g.month) == [2, 3, 4, 5] for _, g in monthly_group
    ):
        raise ValueError("Incomplete service-month grid for the calendar comparison")
    calendar = official[["service"]].copy()
    for side in ["pre", "post"]:
        month_group = endpoints[endpoints.primary_matched_monthly_period == side]
        by_service = month_group.groupby("service")[["calendar_days", "trip_count"]].sum()
        days = by_service.calendar_days.unique().item()
        counts = by_service.trip_count.to_dict()
        counts["all_services"] = sum(counts.values())
        calendar[f"{side}_days"] = days
        calendar[f"{side}_total"] = calendar.service.map(counts).astype(int)
        calendar[f"{side}_daily"] = calendar[f"{side}_total"] / days
    calendar["change_pct"] = 100 * (calendar.post_daily / calendar.pre_daily - 1)
    tables["taxi_calendar"] = calendar[official.columns]

    estimates = pd.read_csv(taxi / "tlc_prepost_descriptive_estimates.csv")
    models = pd.read_csv(taxi / "tlc_prepost_adjusted_models.csv")
    combined = estimates.merge(
        models, how="outer", validate="one_to_one", indicator=True,
        on=["analysis_group", "pre_start", "pre_end", "post_start", "post_end",
            "source_input_fingerprint", "pre_mean_daily_trips", "post_mean_daily_trips"],
    )
    if not combined["_merge"].eq("both").all():
        raise ValueError("Mismatched model and descriptive inputs")
    tables["taxi_balanced"] = select(
        combined, service="analysis_group", pre_days="pre_days", post_days="post_days",
        pre_total="pre_total_trips", post_total="post_total_trips",
        pre_daily="pre_mean_daily_trips", post_daily="post_mean_daily_trips",
        change_pct="percent_difference", low_pct="percent_difference_ci_95_lower",
        high_pct="percent_difference_ci_95_upper", adjusted_pct="adjusted_percent_association",
        adjusted_low_pct="adjusted_percent_ci_95_lower", adjusted_high_pct="adjusted_percent_ci_95_upper",
    )
    zone = pd.read_csv(taxi / "tlc_zone_panel_control_set_sensitivity.csv")
    tables["taxi_zone_sensitivity"] = select(
        zone, "service", "control_set", "control_zones", "treated_zones",
        estimate_pct="percent_association", low_pct="percent_ci_95_lower",
        high_pct="percent_ci_95_upper", placebo_pct="placebo_percent_association",
        placebo_low_pct="placebo_percent_ci_95_lower",
        placebo_high_pct="placebo_percent_ci_95_upper",
        placebo_excludes_zero="placebo_interval_excludes_zero",
    )

    origins = pd.read_csv(subway / "subway_od_inbound_cbd_by_origin_borough_month.csv")
    monthly = origins.groupby(["year", "month"], as_index=False).agg(
        days=("days_in_month", "first"), total=("estimated_monthly_inbound", "sum"),
    )
    monthly["daily"] = monthly.total / monthly.days
    tables["subway_monthly"] = monthly
    matched = pd.read_csv(subway / "subway_od_inbound_cbd_matched_summary.csv")
    tables["subway_comparisons"] = select(
        matched, pre_year="baseline_year", post_year="comparison_year",
        pre_days="baseline_calendar_days", post_days="comparison_calendar_days",
        pre_total="baseline_estimated_inbound", post_total="comparison_estimated_inbound",
        pre_daily="baseline_average_inbound_day", post_daily="comparison_average_inbound_day",
        change_pct="percent_change_average_inbound_day",
    )

    groups = pd.read_parquet(equity / "origin_income_comparable_changes_long.parquet")
    keep = ((groups.comparison == "primary_2024_to_2025")
            & groups.service.isin(["all_services", "subway"])
            & (groups.result_dimension == "income_group"))
    # Respect the analysis's small-baseline suppression. Never export percent_change_raw.
    tables["income"] = select(
        groups[keep], "mode", group="origin_income_group", pre_days="pre_days",
        post_days="post_days", pre_daily="pre_level", post_daily="post_level",
        change_pct="percent_change", low_pct="interval_low", high_pct="interval_high",
    )
    sensitivity = pd.read_csv(equity / "origin_income_geography_sensitivity_ordering.csv")
    keep = sensitivity.service.isin(["all_services", "subway_od"])
    tables["income_sensitivity"] = select(
        sensitivity[keep], "mode", variant="sensitivity_variant",
        **{f"Q{i}_rank_shift": f"Q{i}_rank_shift" for i in range(1, 5)},
        rho="spearman_rank_correlation",
    )

    usage = pd.read_csv(equity / "fair_fares_program_usage_comparisons.csv")
    tables["fair_fares"] = select(
        usage, "pre_year", "post_year", group="comparison_group", category="broad_fare_category",
        pre_daily="pre_mean_daily_entries", post_daily="post_mean_daily_entries",
        change_pct="percent_change", pre_share_pct="pre_share_of_all_paid_pct",
        post_share_pct="post_share_of_all_paid_pct", share_change_pp="share_change_percentage_points",
    )
    regional = pd.read_csv(data / "transit" / "regional_transit_feb_may_summary_2024_2025.csv")
    tables["regional_transit"] = select(
        regional[regional.complete_pair], operator="transit_operator", mode="mode",
        pre_daily="period_mean_daily_ridership_2024", post_daily="period_mean_daily_ridership_2025",
        change_pct="period_mean_daily_percent_change",
    )
    return tables


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("project_root", type=Path, help="Project containing completed data/processed")
    parser.add_argument("--output", type=Path, default=REPO / "outputs" / "rebuilt-results",
                        help="Destination for CSVs. Defaults to outputs/rebuilt-results in this repository.")
    args = parser.parse_args()
    tables = extract(args.project_root)
    expected = {
        "roadway_daily": 147, "roadway_benchmark": 1, "vmt": 36,
        "taxi_cleaning": 60, "taxi_official": 5, "taxi_calendar": 5, "taxi_balanced": 5,
        "taxi_zone_sensitivity": 12, "subway_monthly": 20, "subway_comparisons": 3,
        "income": 13, "income_sensitivity": 13, "fair_fares": 24, "regional_transit": 12,
    }
    counts = {name: len(table) for name, table in tables.items()}
    if counts != expected:
        raise ValueError(f"Unexpected coverage. Review the source tables before exporting. {counts}")
    args.output.mkdir(exist_ok=True, parents=True)
    for name, table in tables.items():
        table.to_csv(args.output / f"{name}.csv", index=False, float_format="%.15g", lineterminator="\n")
        print(f"{name}.csv  {len(table)} rows")


if __name__ == "__main__":
    main()
