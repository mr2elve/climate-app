import streamlit as st

from config import APP_TITLE
from data_loader import load_temperature_data, load_temperature_norms, load_rain_data, load_rain_norms
from ui_sections import render_climate_section

st.set_page_config(page_title="Climate Viewer + AI Analytics", layout="wide")

# =========================
# ЗАГРУЗКА ДАННЫХ
# =========================
temp_df = load_temperature_data()
temp_norms_df = load_temperature_norms()
rain_df = load_rain_data()
rain_norms_df = load_rain_norms()

st.title(APP_TITLE)
st.write("Можно смотреть температуру и осадки, сравнивать с нормами, искать аномалии, пропуски данных и генерировать AI-анализ.")


climate_mode = st.radio("Что анализировать?", ["Температура", "Осадки"], horizontal=True)

if climate_mode == "Температура":
    df = temp_df
    norms_df = temp_norms_df
else:
    df = rain_df
    norms_df = rain_norms_df

available_stations = sorted(set(df["coor"].dropna().unique()) & set(norms_df["coor"].dropna().unique()))
station_map = (
    norms_df[norms_df["coor"].isin(available_stations)][["coor", "city", "station_label"]]
    .drop_duplicates()
    .sort_values("city")
)

station_labels = station_map["station_label"].tolist()
label_to_coor = dict(zip(station_map["station_label"], station_map["coor"]))

min_date = df["date"].min().date()
max_date = df["date"].max().date()

if climate_mode == "Температура":
    col1, col2, col3 = st.columns(3)

    with col1:
        selected_label = st.selectbox("Выбери станцию", station_labels)
        selected_station = label_to_coor[selected_label]

    with col2:
        selected_temp_type = st.selectbox("Тип температуры", ["mean", "max", "min"])

    with col3:
        date_range = st.date_input("Выбери период", value=(min_date, max_date), min_value=min_date, max_value=max_date)

    if len(date_range) != 2:
        st.warning("Выбери начальную и конечную дату.")
        st.stop()

    render_climate_section(
        df=df,
        norms_df=norms_df,
        selected_station=selected_station,
        date_range=date_range,
        value_col=selected_temp_type,
        climate_title="Температура",
        y_label="°C",
        monthly_mode="mean",
        daily_chart_type="line",
    )

else:
    col1, col2 = st.columns(2)

    with col1:
        selected_label = st.selectbox("Выбери станцию", station_labels)
        selected_station = label_to_coor[selected_label]

    with col2:
        date_range = st.date_input("Выбери период", value=(min_date, max_date), min_value=min_date, max_value=max_date)

    if len(date_range) != 2:
        st.warning("Выбери начальную и конечную дату.")
        st.stop()

    render_climate_section(
        df=df,
        norms_df=norms_df,
        selected_station=selected_station,
        date_range=date_range,
        value_col="sum",
        climate_title="Осадки",
        y_label="мм",
        monthly_mode="sum",
        daily_chart_type="bar",
    )
