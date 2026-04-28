import matplotlib.pyplot as plt


def draw_daily_chart(plot_df, value_col, daily_chart_type, title, y_label):
    fig, ax = plt.subplots(figsize=(14, 5))

    if daily_chart_type == "bar":
        ax.bar(plot_df["date"], plot_df[value_col])
    else:
        ax.plot(plot_df["date"], plot_df[value_col])

    ax.set_title(title)
    ax.set_xlabel("Дата")
    ax.set_ylabel(y_label)
    ax.grid(True)
    return fig


def draw_monthly_compare(monthly_compare, station_norms_long, climate_title, city_name, y_label):
    fig, ax = plt.subplots(figsize=(14, 5))

    for year_value in sorted(monthly_compare["year_num"].unique()):
        temp_year = monthly_compare[monthly_compare["year_num"] == year_value]
        ax.plot(temp_year["month_num"], temp_year["actual_value"], marker="o", label=f"Факт {year_value}")

    ax.plot(
        station_norms_long["month_num"],
        station_norms_long["norm_value"],
        marker="o",
        linestyle="--",
        label="Норма",
    )

    ax.set_title(f"{climate_title} vs норма — {city_name}")
    ax.set_xlabel("Месяц")
    ax.set_ylabel(y_label)
    ax.set_xticks(range(1, 13))
    ax.grid(True)
    ax.legend()
    return fig


def draw_monthly_anomaly(monthly_compare, city_name, climate_title):
    fig, ax = plt.subplots(figsize=(14, 5))

    for year_value in sorted(monthly_compare["year_num"].unique()):
        temp_year = monthly_compare[monthly_compare["year_num"] == year_value]
        ax.plot(temp_year["month_num"], temp_year["anomaly"], marker="o", label=str(year_value))

    ax.axhline(0, linestyle="--")
    ax.set_title(f"Аномалия по месяцам — {city_name} | {climate_title}")
    ax.set_xlabel("Месяц")
    ax.set_ylabel("Аномалия")
    ax.set_xticks(range(1, 13))
    ax.grid(True)
    ax.legend()
    return fig


def draw_yearly_anomaly(yearly_actual, city_name, climate_title):
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar(yearly_actual["year_num"].astype(str), yearly_actual["year_anomaly"])
    ax.axhline(0, linestyle="--")
    ax.set_title(f"Годовая аномалия — {city_name} | {climate_title}")
    ax.set_xlabel("Год")
    ax.set_ylabel("Аномалия")
    ax.grid(True, axis="y")
    return fig


def draw_heatmap(heatmap_df, city_name, climate_title):
    fig, ax = plt.subplots(figsize=(12, 6))
    im = ax.imshow(heatmap_df, aspect="auto")

    ax.set_title(f"Тепловая карта аномалий — {city_name} | {climate_title}")
    ax.set_xlabel("Месяц")
    ax.set_ylabel("Год")
    ax.set_xticks(range(len(heatmap_df.columns)))
    ax.set_xticklabels(heatmap_df.columns)
    ax.set_yticks(range(len(heatmap_df.index)))
    ax.set_yticklabels(heatmap_df.index)

    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label("Аномалия")
    return fig


def draw_yearly_dynamics(yearly, city_name, climate_title, y_label):
    yearly_sorted = yearly.sort_values("year_num")

    fig, ax = plt.subplots(figsize=(14, 5))
    ax.plot(yearly_sorted["year_num"], yearly_sorted["year_value"], marker="o")
    ax.set_title(f"Динамика по годам — {city_name} | {climate_title}")
    ax.set_xlabel("Год")
    ax.set_ylabel(y_label)
    ax.grid(True)
    return fig
