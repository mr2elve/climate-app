import pandas as pd
import streamlit as st

from ai_analysis import make_ai_summary
from analytics import calculate_monthly_compare, build_analytics_tables
from charts import (
    draw_daily_chart,
    draw_monthly_compare,
    draw_monthly_anomaly,
    draw_yearly_anomaly,
    draw_heatmap,
    draw_yearly_dynamics,
)
from data_loader import get_monthly_norms_long


def render_extra_analytics(plot_df, filtered_df, monthly_compare, value_col, monthly_mode, climate_title, y_label, city_name, selected_station, date_range):
    st.subheader(f"8. Расширенная аналитика — {climate_title}")

    yearly, pos_anom, neg_anom, gaps, stats = build_analytics_tables(
        plot_df, filtered_df, monthly_compare, value_col, monthly_mode
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Записей с данными", stats["records_with_value"])
    c2.metric("Пропуски", stats["missing_values"])
    c3.metric("Пропуски, %", f'{stats["missing_percent"]}%')
    c4.metric("Станд. отклонение", stats["std"])

    st.markdown("#### Рейтинг годов")
    if monthly_mode == "mean":
        st.caption("Для температуры: годы отсортированы по средней температуре.")
    else:
        st.caption("Для осадков: годы отсортированы по суммарному количеству осадков.")
    st.dataframe(yearly, use_container_width=True)
    st.pyplot(draw_yearly_dynamics(yearly, city_name, climate_title, y_label))

    st.markdown("#### Самые сильные положительные аномалии")
    st.dataframe(pos_anom, use_container_width=True)

    st.markdown("#### Самые сильные отрицательные аномалии")
    st.dataframe(neg_anom, use_container_width=True)

    st.markdown("#### Периоды без данных")
    if gaps.empty:
        st.success("Существенных периодов без данных не найдено.")
    else:
        st.dataframe(gaps, use_container_width=True)

    st.markdown("#### Описательная статистика")
    stats_df = pd.DataFrame([stats]).T.reset_index()
    stats_df.columns = ["Показатель", "Значение"]
    st.dataframe(stats_df, use_container_width=True)

    st.subheader("9. AI-анализ данных")
    st.write("AI использует уже рассчитанные таблицы: рейтинг годов, месячные аномалии, пропуски и статистику.")

    if st.button("Сгенерировать AI-анализ"):
        with st.spinner("Генерируется AI-анализ..."):
            ai_text = make_ai_summary(
                city_name=city_name,
                selected_station=selected_station,
                climate_title=climate_title,
                y_label=y_label,
                date_range=date_range,
                yearly=yearly,
                pos_anom=pos_anom,
                neg_anom=neg_anom,
                gaps=gaps,
                stats=stats,
            )
            st.markdown(ai_text)


def render_climate_section(df, norms_df, selected_station, date_range, value_col, climate_title, y_label, monthly_mode="mean", daily_chart_type="line"):
    start_date, end_date = date_range

    filtered_df = df[
        (df["coor"] == selected_station)
        & (df["date"].dt.date >= start_date)
        & (df["date"].dt.date <= end_date)
    ].copy()

    station_norms_long = get_monthly_norms_long(norms_df, selected_station, value_name="norm_value")
    station_norm = norms_df[norms_df["coor"] == selected_station]

    if station_norm.empty:
        st.error("Для выбранной станции не найдены климатические нормы.")
        return

    station_norm_row = station_norm.iloc[0]
    year_norm = station_norm_row["year"]
    city_name = station_norm_row["city"]

    st.subheader(f"{climate_title}: {city_name} ({selected_station})")
    st.write(f"Найдено строк: {len(filtered_df)}")

    if filtered_df.empty:
        st.warning("По выбранным параметрам данных нет.")
        return

    st.dataframe(filtered_df.head(20), use_container_width=True)
    plot_df = filtered_df.dropna(subset=[value_col]).copy()

    if plot_df.empty:
        st.warning(f"Для выбранного периода нет числовых значений: {climate_title.lower()}.")
        return

    st.subheader(f"1. Ежедневные данные — {climate_title}")
    st.pyplot(draw_daily_chart(
        plot_df,
        value_col,
        daily_chart_type,
        f"{city_name} ({selected_station}) | {climate_title} | {start_date} — {end_date}",
        y_label,
    ))

    monthly_compare = calculate_monthly_compare(plot_df, station_norms_long, value_col, monthly_mode)
    compare_title = "Среднемесячное значение" if monthly_mode == "mean" else "Месячная сумма"

    st.subheader(f"2. {compare_title} vs климатическая норма — {climate_title}")
    st.dataframe(monthly_compare, use_container_width=True)
    st.pyplot(draw_monthly_compare(monthly_compare, station_norms_long, climate_title, city_name, y_label))

    st.subheader(f"3. Аномалия по месяцам (факт - норма) — {climate_title}")
    st.pyplot(draw_monthly_anomaly(monthly_compare, city_name, climate_title))

    if monthly_mode == "mean":
        yearly_actual = plot_df.groupby("year_num", as_index=False)[value_col].mean().rename(columns={value_col: "actual_year_value"})
    else:
        yearly_actual = plot_df.groupby("year_num", as_index=False)[value_col].sum().rename(columns={value_col: "actual_year_value"})

    yearly_actual["year_norm"] = year_norm
    yearly_actual["year_anomaly"] = yearly_actual["actual_year_value"] - yearly_actual["year_norm"]

    st.subheader(f"4. Годовая аномалия — {climate_title}")
    st.dataframe(yearly_actual, use_container_width=True)
    st.pyplot(draw_yearly_anomaly(yearly_actual, city_name, climate_title))

    st.subheader(f"5. Тепловая карта аномалий — {climate_title}")
    heatmap_df = monthly_compare.pivot(index="year_num", columns="month_num", values="anomaly")
    if not heatmap_df.empty:
        st.pyplot(draw_heatmap(heatmap_df, city_name, climate_title))

    st.subheader(f"6. Краткая статистика — {climate_title}")
    stat_col1, stat_col2, stat_col3 = st.columns(3)

    with stat_col1:
        value = plot_df[value_col].mean() if monthly_mode == "mean" else plot_df[value_col].sum()
        st.metric("Среднее/сумма фактического периода", f"{value:.2f}")

    with stat_col2:
        st.metric("Годовая норма", f"{year_norm:.2f}")

    with stat_col3:
        period_value = plot_df[value_col].mean() if monthly_mode == "mean" else plot_df[value_col].sum()
        st.metric("Аномалия периода", f"{period_value - year_norm:.2f}")

    st.write(plot_df[value_col].describe())

    st.subheader(f"7. Скачать данные — {climate_title}")
    download_df = plot_df.copy()
    download_df["city"] = city_name
    download_df["climate_type"] = climate_title

    csv_download = download_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label=f"Скачать данные CSV — {climate_title}",
        data=csv_download,
        file_name=f"{city_name}_{selected_station}_{climate_title}_{start_date}_{end_date}.csv",
        mime="text/csv",
    )

    render_extra_analytics(
        plot_df=plot_df,
        filtered_df=filtered_df,
        monthly_compare=monthly_compare,
        value_col=value_col,
        monthly_mode=monthly_mode,
        climate_title=climate_title,
        y_label=y_label,
        city_name=city_name,
        selected_station=selected_station,
        date_range=date_range,
    )
