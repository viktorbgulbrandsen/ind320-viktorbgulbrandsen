import streamlit as st

st.title("Norwegian reservoirs, weather and power flows")

st.write("This app follows how full the Norwegian hydropower reservoirs are, week by week from "
         "1995 until now, and what moves the fill level. There are 4 main parts in the menu on "
         "the left, with subpages.")

st.markdown("**Explore** is the data as it comes, before any method is used on it.")
st.markdown(
    "- **Latest week** shows the fill level of every area in the newest week, as given by the "
    "Norwegian Water Resources and Energy Directorate (NVE).\n"
    "- **Reservoir data** shows one of the five numbers NVE gives per area and week, as lines "
    "over time and as a table.\n"
    "- **Cross-border electricity flows** shows the electricity going in and out of Norway on "
    "one connection, as given by the European Network of Transmission System Operators for "
    "Electricity (ENTSO-E).\n"
    "- **Area map** shows the areas on a map, coloured by the fill level or the weather of one "
    "week. A click on an area picks it for the other pages."
)

st.markdown("**Outliers** is the data taken apart, to see what is regular and what stands out.")
st.markdown(
    "- **Time series decomposition** shows the fill level of one area split into trend, season "
    "and remainder with STL from statsmodels, and as a spectrogram with the short-time Fourier "
    "transform from scipy.\n"
    "- **Weather outliers** shows the hourly temperature or precipitation of one area in 2024 "
    "and marks the hours that stand out, as given by ERA5 from Open-Meteo.\n"
    "\nWeather is fetched from Open-Meteo. When Open-Meteo does not answer, the pages use a copy "
    "of the same weather stored in MongoDB and say so under the plot."
)

st.markdown("**Predict** is the data put together, to say something about the weeks ahead.")
st.markdown(
    "- **Weather and fill level** shows how closely a weather variable and the fill level move "
    "together through the year.\n"
    "- **Fill level forecast** shows a forecast of the fill level for the weeks ahead, made with "
    "SNARIMAX from river, next to what happened where that is known."
)
