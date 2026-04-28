import pandas as pd


def calculate_monthly_compare(plot_df, station_norms_long, value_col, monthly_mode):
    if monthly_mode == "mean":
        monthly_actual = (
            plot_df.groupby(["year_num", "month_num"], as_index=False)[value_col]
            .mean()
            .rename(columns={value_col: "actual_value"})
        )
    else:
        monthly_actual = (
            plot_df.groupby(["year_num", "month_num"], as_index=False)[value_col]
            .sum()
            .rename(columns={value_col: "actual_value"})
        )

    monthly_compare = monthly_actual.merge(
        station_norms_long[["month_num", "norm_value"]],
        on="month_num",
        how="left",
    )
    monthly_compare["anomaly"] = monthly_compare["actual_value"] - monthly_compare["norm_value"]
    return monthly_compare


def find_missing_periods(filtered_df, value_col, min_gap_days=3):
    if filtered_df.empty:
        return pd.DataFrame(columns=["start_date", "end_date", "days"])

    start = filtered_df["date"].min().normalize()
    end = filtered_df["date"].max().normalize()
    full_dates = pd.DataFrame({"date": pd.date_range(start, end, freq="D")})

    existing = filtered_df[["date", value_col]].copy()
    existing["date"] = existing["date"].dt.normalize()

    merged = full_dates.merge(existing, on="date", how="left")
    merged["is_missing"] = merged[value_col].isna()

    missing = merged[merged["is_missing"]].copy()
    if missing.empty:
        return pd.DataFrame(columns=["start_date", "end_date", "days"])

    missing["group"] = (missing["date"].diff().dt.days.ne(1)).cumsum()
    gaps = (
        missing.groupby("group")
        .agg(start_date=("date", "min"), end_date=("date", "max"), days=("date", "count"))
        .reset_index(drop=True)
    )
    return gaps[gaps["days"] >= min_gap_days].sort_values("days", ascending=False)


def build_analytics_tables(plot_df, filtered_df, monthly_compare, value_col, monthly_mode):
    if monthly_mode == "mean":
        yearly = (
            plot_df.groupby("year_num", as_index=False)[value_col]
            .mean()
            .rename(columns={value_col: "year_value"})
        )
    else:
        yearly = (
            plot_df.groupby("year_num", as_index=False)[value_col]
            .sum()
            .rename(columns={value_col: "year_value"})
        )

    yearly["available_days"] = plot_df.groupby("year_num")[value_col].count().values
    yearly = yearly.sort_values("year_value", ascending=False)

    positive_anomalies = monthly_compare.sort_values("anomaly", ascending=False).head(10)
    negative_anomalies = monthly_compare.sort_values("anomaly", ascending=True).head(10)
    gaps = find_missing_periods(filtered_df, value_col, min_gap_days=3)

    stats = {
        "records_total": int(len(filtered_df)),
        "records_with_value": int(plot_df[value_col].notna().sum()),
        "missing_values": int(filtered_df[value_col].isna().sum()),
        "missing_percent": round(float(filtered_df[value_col].isna().mean() * 100), 2) if len(filtered_df) else 0,
        "mean": round(float(plot_df[value_col].mean()), 2),
        "median": round(float(plot_df[value_col].median()), 2),
        "min": round(float(plot_df[value_col].min()), 2),
        "max": round(float(plot_df[value_col].max()), 2),
        "std": round(float(plot_df[value_col].std()), 2),
    }

    return yearly, positive_anomalies, negative_anomalies, gaps, stats
