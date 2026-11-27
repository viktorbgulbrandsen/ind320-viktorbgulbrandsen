import sys
from pathlib import Path

import streamlit as st

#streamlit.app runs this file so it has to stay at the root
#part 2 and part 3 both live in the app
PART2 = Path(__file__).parent / "project2"
PART3 = Path(__file__).parent / "project3"

#project3 goes first
#its utils package also reaches the files of project2/utils
#so utils.nve and utils.mongo and utils.quality all import
sys.path.insert(0, str(PART2))
sys.path.insert(0, str(PART3))

#wide layout for every page
#set once before the navigation
st.set_page_config(layout="wide")

#home on top then three groups by kind of task
pages = {
    "": [
        st.Page("src/app/pages/home.py", title="Home"),
    ],
    "Explore": [
        st.Page("src/app/pages/latest_week.py", title="Latest week"),
        st.Page("src/app/pages/reservoir_data.py", title="Reservoir data"),
        st.Page("src/app/pages/cross_border_flows.py", title="Cross-border electricity flows"),
        st.Page("src/app/pages/area_map.py", title="Area map"),
    ],
    "Outliers": [
        st.Page("src/app/pages/time_series_decomposition.py", title="Time series decomposition"),
        st.Page("src/app/pages/weather_outliers.py", title="Weather outliers"),
    ],
    "Predict": [
        st.Page("src/app/pages/weather_correlation.py", title="Weather and fill level"),
        st.Page("src/app/pages/fill_level_forecast.py", title="Fill level forecast"),
    ],
}

menu = st.navigation(pages)
menu.run()
