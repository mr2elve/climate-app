import pandas as pd
import streamlit as st
from config import TEMP_CSV_FILE, TEMP_NORMS_FILE, RAIN_CSV_FILE, RAIN_NORMS_FILE

NA_VALUES = ["-", " -", "- ", "     - ", "    -", "   -", "  -", ""]


def _prepare_common_columns(df):
    df.columns = [str(c).strip().lower() for c in df.columns]
    df["coor"] = pd.to_numeric(df["coor"], errors="coerce").astype("Int64")
    df = df.dropna(subset=["coor", "date"]).copy()
    df["year_num"] = df["date"].dt.year
    df["month_num"] = df["date"].dt.month
    df["month_name"] = df["date"].dt.strftime("%b")
    return df.sort_values(["coor", "date"]).reset_index(drop=True)


@st.cache_data
def load_temperature_data():
    df = pd.read_csv(
        TEMP_CSV_FILE,
        parse_dates=["date"],
        na_values=NA_VALUES,
        keep_default_na=True,
    )
    df = _prepare_common_columns(df)

    for col in ["mean", "max", "min"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").astype("float32")

    return df


@st.cache_data
def load_rain_data():
    df = pd.read_csv(
        RAIN_CSV_FILE,
        parse_dates=["date"],
        na_values=NA_VALUES,
        keep_default_na=True,
    )
    df = _prepare_common_columns(df)

    if "sum" in df.columns:
        df["sum"] = pd.to_numeric(df["sum"], errors="coerce").astype("float32")

    return df


def _load_norms(file_path):
    norms = pd.read_excel(file_path)
    norms.columns = [str(c).strip().lower() for c in norms.columns]

    norms["coor"] = pd.to_numeric(norms["coor"], errors="coerce").astype("Int64")
    norms["station_label"] = norms["city"].astype(str) + " (" + norms["coor"].astype(str) + ")"

    month_cols = [f"month{i}" for i in range(1, 13)]
    for col in month_cols + ["year"]:
        if col in norms.columns:
            norms[col] = pd.to_numeric(norms[col], errors="coerce")

    return norms


@st.cache_data
def load_temperature_norms():
    return _load_norms(TEMP_NORMS_FILE)


@st.cache_data
def load_rain_norms():
    return _load_norms(RAIN_NORMS_FILE)


def get_monthly_norms_long(norms_df, selected_station, value_name="norm_value"):
    station_norms = norms_df[norms_df["coor"] == selected_station].copy()

    if station_norms.empty:
        return pd.DataFrame(columns=["month_num", value_name])

    month_cols = [f"month{i}" for i in range(1, 13)]
    long_df = station_norms.melt(
        id_vars=["city", "coor", "year", "station_label"],
        value_vars=month_cols,
        var_name="month_col",
        value_name=value_name,
    )

    long_df["month_num"] = long_df["month_col"].str.extract(r"(\d+)").astype(int)
    return long_df[["city", "coor", "year", "station_label", "month_num", value_name]].sort_values("month_num")
