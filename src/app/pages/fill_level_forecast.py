import plotly.graph_objects as go
import streamlit as st

from src.app.area_selector import choose_area
from src.app.cached_data import get_fill, get_rates, get_weather, show_weather_source
from src.app.theme import BLUE, RED
from src.data.bind import bind
from src.methods.regression.forecast import forecast_fill

#the sources that can be added to the fill level
SOURCES = ["Euro rate", "US dollar rate", "Precipitation (2024 only)", "Temperature (2024 only)"]

st.title("Fill level forecast")

st.write("This page shows a forecast of the fill level of one area, week by week. The fill level "
         "is from NVE. The forecast can lean on other sources as well, the exchange rates from "
         "Norges Bank and the weather computed by the ERA5 model.")
st.write("The forecast is made with SNARIMAX (seasonal non-linear autoregressive integrated "
         "moving average with exogenous inputs) through river. The model learns one week at a "
         "time from the weeks before the forecast starts. It then forecasts dynamically, so each "
         "forecast week is built on the forecast weeks before it. p, d and q set how many "
         "earlier weeks, differences and earlier errors the model uses, and sp, sd and sq set "
         "the same one year back.")
st.write("First select an area type and its area, the sources to add and the week the training "
         "ends. Then adjust the training length, the horizon and the model. Press Play, and the "
         "forecast is drawn week by week, next to what happened where that is known.")

area = choose_area()
picked = st.pills("Sources to add", SOURCES, selection_mode="multi")

fill = bind(area, {"fill": get_fill()})["fill"]
last = str(fill.index[-1].date())

sources = {"fill": get_fill()}
if "Euro rate" in picked:
    sources["euro"] = get_rates("EUR", "1999-01-01", last)
if "US dollar rate" in picked:
    sources["dollar"] = get_rates("USD", "1999-01-01", last)
if "Precipitation (2024 only)" in picked:
    sources["rain"] = get_weather(area, 2024, "precipitation")
if "Temperature (2024 only)" in picked:
    sources["temperature"] = get_weather(area, 2024, "temperature_2m")
if "rain" in sources or "temperature" in sources:
    show_weather_source([area], 2024)
table = bind(area, sources).dropna()

#the week is kept in the session so it is the same as on the map
weeks = list(table.index.date)
end = weeks[-1]
if st.session_state.get("week") in weeks:
    end = st.session_state["week"]
end = st.select_slider("Training ends (week ending)", options=weeks, value=end)
st.session_state["week"] = end

left, right = st.columns(2)
history = left.slider("Training length (weeks)", 26, 1040, 520, step=26)
horizon = right.slider("Horizon (weeks)", 4, 52, 12)

first, second, third = st.columns(3)
p = first.number_input("p, earlier weeks used", 0, 8, 2)
d = second.number_input("d, times differenced", 0, 2, 1)
q = third.number_input("q, earlier errors used", 0, 8, 4)
sp = first.number_input("sp, same weeks of earlier years", 0, 2, 0)
sd = second.number_input("sd, times differenced by a year", 0, 1, 0)
sq = third.number_input("sq, errors of earlier years", 0, 2, 0)

training = table.loc[:str(end)]
forecast = forecast_fill(training, horizon, history, p, d, q, 52, sp, sd, sq) * 100
forecast = forecast.clip(0, 100)

#two years of history and the weeks that came after the training
past = fill.loc[:str(end)].iloc[-104:] * 100
after = fill.loc[str(end):].iloc[1:horizon + 1] * 100

fig = go.Figure()
fig.add_scatter(x=past.index, y=past, name="Fill level (%)", line_color=BLUE)
fig.add_scatter(x=after.index, y=after, name="What happened", line_color=BLUE, line_dash="dot")
fig.add_scatter(x=forecast.index, y=forecast, name="Forecast", line_color=RED)

#one frame per forecast week so play draws it week by week
frames = []
for week in range(1, len(forecast) + 1):
    line = go.Scatter(x=forecast.index[:week], y=forecast.iloc[:week])
    frames.append(go.Frame(data=[line], traces=[2]))
fig.frames = frames

play = {"label": "Play", "method": "animate", "args": [None, {"frame": {"duration": 200}}]}
fig.update_layout(updatemenus=[{"type": "buttons", "buttons": [play], "x": 0, "y": 1.15}],
                  xaxis_title="Week ending", yaxis_title="Fill level (%)",
                  legend_orientation="h", legend_y=1.12, legend_x=0.2, height=550)
fig.update_xaxes(range=[past.index[0], forecast.index[-1]])
fig.update_yaxes(range=[0, 100])
st.plotly_chart(fig, width="stretch")

#how far off the forecast was where the real weeks are known
if len(after) > 0:
    error = (forecast.iloc[:len(after)].to_numpy() - after.to_numpy())
    st.metric("Mean error against what happened (percent points)", f"{abs(error).mean():.1f}")
