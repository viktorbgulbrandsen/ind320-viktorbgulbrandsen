import plotly.express as px
import streamlit as st

from src.app.cached_data import get_fill
from src.data.bindings import AREAS, Bindings

#the names nve gives its areas
NAMES = {
    "NO": "Norway",
    "NO1": "NO1 South-east",
    "NO2": "NO2 South-west",
    "NO3": "NO3 Mid",
    "NO4": "NO4 North",
    "NO5": "NO5 West",
    "VASS1": "VASS1 South-east",
    "VASS2": "VASS2 West",
    "VASS3": "VASS3 Mid and north",
}

st.title("Latest week")

fill = get_fill()

#the newest week nve has published
last = None
for bindings in fill:
    if last is None or bindings.sunday() > last.sunday():
        last = bindings

st.write(f"This page shows how full the reservoirs are in the newest week published by the "
         f"Norwegian Water Resources and Energy Directorate (NVE), the week that ended on "
         f"{last.sunday()}. There is one bar per area, coloured by the kind of area.")
st.write("The areas come in three kinds, all defined by NVE. A price area is one of the five "
         "zones the Norwegian power market is split into, each with its own electricity price. "
         "A water region is a part of the country grouped by river systems. Norway is the sum "
         "of all those mentioned.")

labels = []
kinds = []
values = []
for area in AREAS:
    labels.append(NAMES[area])
    if area == "NO":
        kinds.append("Whole country")
    elif area.startswith("NO"):
        kinds.append("Price areas (NO1 to NO5)")
    else:
        kinds.append("Water regions (VASS1 to VASS3)")
    values.append(fill[Bindings(area, last.year, last.week)] * 100)

names = {"x": "Area", "y": "Fill level (%)", "color": "Kind of area"}
fig = px.bar(x=labels, y=values, color=kinds, labels=names)
fig.update_yaxes(range=[0, 100])
st.plotly_chart(fig)
