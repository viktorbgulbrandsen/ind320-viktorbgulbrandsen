import streamlit as st
from plotly.subplots import make_subplots

from src.app.area_names import KINDS
from src.app.cached_data import get_fill
from src.app.theme import BLUE, SCALE
from src.data.bind import bind
from src.methods.decompose.seasonal_trend_decomposition import stl_parts
from src.methods.decompose.spectrogram import spectrogram

st.title("Time series decomposition")

st.write("This page shows two methods, broadly called time series decomposition, on the fill "
         "level from NVE, week by week from 1995 until now.")
st.write("The first method splits the fill level into a trend, a season that repeats every 52 "
         "weeks and a remainder. It uses Loess (locally estimated scatterplot smoothing), a "
         "smoother that fits a small weighted line around each point, through STL in the module "
         "statsmodels.")
st.write("The second method is a spectrogram. It uses the short-time Fourier transform through "
         "stft in the module scipy, which cuts the fill level into overlapping segments and "
         "measures how strong each rhythm is in each segment, counted in cycles per year.")
st.write("Select a kind of area and an area. The first tab will now show the three parts from "
         "STL, and the second tab the spectrogram.")

kinds = list(KINDS)
kind = st.radio("Kind of area", kinds, horizontal=True)
names = KINDS[kind]
area = st.radio("Area", list(names), horizontal=True, format_func=names.get)

#one weekly series for the chosen area in percent
series = bind(area, {"fill": get_fill()})["fill"] * 100

stl_tab, spectrogram_tab = st.tabs(["STL", "Spectrogram"])

with stl_tab:
    left, right = st.columns(2)
    seasonal = left.slider("Seasonal smoothing span (years in odd steps)", min_value=3,
                           max_value=105, value=13, step=2)
    trend = right.slider("Trend smoothing span (weeks in odd steps)", min_value=53, max_value=261,
                         value=105, step=2)

    trend_part, season_part, remainder = stl_parts(series, seasonal, trend)

    titles = ["Fill level (%)", "Trend", "Season", "Remainder"]
    parts = [series, trend_part, season_part, remainder]
    fig = make_subplots(rows=4, cols=1, shared_xaxes=True, vertical_spacing=0.06,
                        subplot_titles=titles)
    for row in range(4):
        fig.add_scatter(x=series.index, y=parts[row], line_color=BLUE, row=row + 1, col=1)
    fig.update_xaxes(title_text="Week ending", row=4, col=1)
    fig.update_layout(height=800, showlegend=False)
    st.plotly_chart(fig, key="stl")

with spectrogram_tab:
    left, right = st.columns(2)
    window_length = left.slider("Segment length (weeks)", min_value=16, max_value=260, value=104,
                                step=4)
    #the overlap must stay below the segment length
    overlap = right.slider("Segment overlap (weeks)", min_value=0, max_value=window_length - 2,
                           value=min(78, window_length - 2), step=2)

    frequency, centres, amplitude = spectrogram(series, window_length, overlap)

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.35, 0.65])
    fig.add_scatter(x=series.index, y=series, line_color=BLUE, row=1, col=1)
    colorbar = dict(title="Amplitude", len=0.65, y=0, yanchor="bottom")
    fig.add_heatmap(x=centres, y=frequency, z=amplitude, colorscale=SCALE, colorbar=colorbar,
                    row=2, col=1)
    fig.update_yaxes(title_text="Fill level (%)", row=1, col=1)
    #above 6 cycles per year the reservoirs show nothing
    fig.update_yaxes(title_text="Frequency (cycles per year)", range=[0, 6], row=2, col=1)
    fig.update_xaxes(title_text="Week ending", row=2, col=1)
    fig.update_layout(height=650, showlegend=False)
    st.plotly_chart(fig, key="spectrogram")
