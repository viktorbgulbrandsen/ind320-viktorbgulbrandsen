import streamlit as st
from plotly.subplots import make_subplots

from src.app.area_names import KINDS
from src.app.cached_data import get_fill, get_weather
from src.app.theme import BLUE, RED, SOFT_BLUE
from src.data.bind import bind
from src.methods.regression.sliding_window_correlation import sliding_correlation

#the two weather variables stored in mongodb
VARIABLES = {
    "Precipitation per week (mm)": "precipitation",
    "Mean temperature per week (°C)": "temperature_2m",
}

st.title("Weather and fill level")

st.write("This page shows how the weather and the fill level move together, week by week for "
         "2024. Weather is computed by the ERA5 model, with precipitation summed and temperature "
         "averaged and fill level from NVE.")
st.write("The relationship between these two variables, weather and fill level, is estimated "
         "using sliding-window correlation through pandas. Each weekly estimate is calculated by "
         "taking a window of weeks centred on the current week and computing the correlation "
         "between the weather and fill-level observations within that window. A time lag can be "
         "added, so that the correlation is computed over a window further back in time, "
         "potentially showing effects of weather that reach the reservoirs only after some "
         "weeks, such as snow that melts.")
st.write("First select an area type and its area, a weather variable and adjust the window size "
         "and time lag. The upper panel shows weather variable and fill levels on the same "
         "standardized axes. The lower panel shows their rolling correlation.")

kinds = list(KINDS)
kind = st.radio("Kind of area", kinds, horizontal=True)
names = KINDS[kind]
area = st.radio("Area", list(names), horizontal=True, format_func=names.get)
name = st.radio("Weather variable", list(VARIABLES), horizontal=True)

left, right = st.columns(2)
window = left.slider("Window (weeks)", 4, 26, 8)
lag = right.slider("Time lag (weeks)", 0, 12, 0)

#weather is stored for 2024 so the table is that year
sources = {"fill": get_fill(), "weather": get_weather(area, 2024, VARIABLES[name])}
table = bind(area, sources).dropna()
swc = sliding_correlation(table["weather"], table["fill"], window, lag)

#the weather is drawn where it is compared so a lag moves the line
weather = table["weather"].shift(lag)
weather_name = name
if lag > 0:
    weather_name = f"{name}, moved {lag} weeks later"
fill = table["fill"] * 100

#mean zero and standard deviation one so two units fit one axis
weather_scaled = (weather - weather.mean()) / weather.std()
fill_scaled = (fill - fill.mean()) / fill.std()

titles = ["Weather and fill level on one scale", f"Correlation in a window of {window} weeks"]
fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1, row_heights=[0.6, 0.4],
                    subplot_titles=titles)
#a line along the bottom so the fill level can be shaded down to it
bottom = min(weather_scaled.min(), fill_scaled.min()) - 0.3
fig.add_scatter(x=table.index, y=[bottom] * len(table), line_width=0, showlegend=False,
                hoverinfo="skip", row=1, col=1)
#the real value is shown when a point is hovered
fig.add_scatter(x=table.index, y=fill_scaled, name="Fill level (%)", line_color=BLUE,
                fill="tonexty", fillcolor=SOFT_BLUE, customdata=fill,
                hovertemplate="%{customdata:.1f}", row=1, col=1)
fig.add_scatter(x=table.index, y=weather_scaled, name=weather_name, line_color=RED,
                line_width=1.5, customdata=weather, hovertemplate="%{customdata:.1f}", row=1,
                col=1)
fig.add_scatter(x=swc.index, y=swc, name="Correlation", line_color="black", showlegend=False,
                row=2, col=1)
fig.add_hline(y=0, line_dash="dot", line_color="gray", row=2, col=1)
fig.update_yaxes(showticklabels=False, zeroline=False, range=[bottom, None], row=1, col=1)
fig.update_yaxes(title_text="Correlation", range=[-1, 1], row=2, col=1)
fig.update_xaxes(title_text="Week ending", row=2, col=1)
fig.update_layout(height=700, legend_orientation="h", legend_y=1.12, hovermode="x unified")
st.plotly_chart(fig, width="stretch")
