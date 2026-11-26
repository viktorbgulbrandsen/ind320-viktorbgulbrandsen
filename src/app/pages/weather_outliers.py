import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.app.area_names import KINDS
from src.app.cached_data import get_weather_hours
from src.app.theme import RED
from src.methods.outliers.local_outlier_factor import lof_anomalies
from src.methods.outliers.statistical_process_control import remove_slow, spc_limits

#the two weather variables stored in mongodb
VARIABLES = {"Temperature (°C)": "temperature_2m", "Precipitation (mm)": "precipitation"}

st.title("Weather outliers")
st.write("This page shows outliers in the weather model ERA5, hour by hour for 2024. ERA5 is "
         "the stored solution of a set of PDEs for the atmosphere, giving temperature, "
         "precipitation and other weather for every hour and every square of a grid over the "
         "globe. To construct the weather series of an area, we read that solution at 50 random "
         "points inside the area through the Open-Meteo archive API and compute the mean for "
         "each hour, which then goes into two methods.")
st.write("The first method is statistical process control (SPC). It removes the slow part of the "
         "series with a discrete cosine transform through dct in the module scipy, and marks the "
         "hours that lie outside limits set by the median and the median absolute deviation. The "
         "second method is the local outlier factor (LOF) through scikit-learn's "
         "LocalOutlierFactor. It is a nearest-neighbour method, for each point computing its 20 "
         "nearest neighbours and marking those whose local density deviates most from that of "
         "their neighbours.")
st.write("Select a kind of area, an area and a weather variable. The first tab will now show the "
         "hours outside the SPC limits, and the second tab the hours LOF marks.")

kinds = list(KINDS)
kind = st.radio("Kind of area", kinds, horizontal=True)
names = KINDS[kind]
area = st.radio("Area", list(names), horizontal=True, format_func=names.get)
name = st.radio("Weather variable", list(VARIABLES), horizontal=True)
series = get_weather_hours(area, 2024, VARIABLES[name])

spc_tab, lof_tab = st.tabs(["Outliers (SPC)", "Anomalies (LOF)"])

with spc_tab:
    left, right = st.columns(2)
    cutoff = left.slider("Cut-off frequency (cycles per year)", min_value=1, max_value=365,
                         value=12)
    n_std = right.slider("Width of the limits (standard deviations)", min_value=1.0,
                         max_value=6.0, value=3.0, step=0.5)

    satv = remove_slow(series, cutoff)
    low, high = spc_limits(satv, n_std)
    outlier = (satv < low) | (satv > high)
    #the limits are drawn on top of the slow part that the filter removed
    slow = series.to_numpy() - satv

    fig = go.Figure()
    fig.add_scatter(x=series.index, y=series, name=name)
    fig.add_scatter(x=series.index[outlier], y=series[outlier], name="Outliers", mode="markers",
                    marker_color=RED, marker_size=4)
    fig.add_scatter(x=series.index, y=slow + high, name="Upper SPC limit", line_color="black",
                    line_dash="dash")
    fig.add_scatter(x=series.index, y=slow + low, name="Lower SPC limit", line_color="black",
                    line_dash="dot")
    fig.update_layout(xaxis_title="Time", yaxis_title=name)
    st.plotly_chart(fig, key="spc")

    first, second, third = st.columns(3)
    first.metric("Outliers", int(outlier.sum()))
    second.metric("Share of hours", f"{outlier.mean() * 100:.2f} %")
    third.metric("Band around the slow part", f"{low:.2f} to {high:.2f}")

    table = pd.DataFrame({"Time (UTC)": series.index[outlier], name: series[outlier].to_numpy()})
    st.dataframe(table, hide_index=True)

with lof_tab:
    percent = st.slider("Share of hours marked (%)", min_value=0.1, max_value=10.0, value=1.0,
                        step=0.1)
    flagged, scores = lof_anomalies(series, percent / 100)

    fig = go.Figure()
    fig.add_scatter(x=series.index, y=series, name=name)
    fig.add_scatter(x=series.index[flagged], y=series[flagged], name="LOF anomalies",
                    mode="markers", marker_color=RED)
    fig.update_layout(xaxis_title="Time", yaxis_title=name)
    st.plotly_chart(fig, key="lof")

    first, second = st.columns(2)
    first.metric("Anomalies", int(flagged.sum()))
    second.metric("Share of hours", f"{flagged.mean() * 100:.2f} %")

    table = pd.DataFrame({"Time (UTC)": series.index[flagged], name: series[flagged].to_numpy(),
                          "LOF score": scores[flagged]})
    st.dataframe(table, hide_index=True)
