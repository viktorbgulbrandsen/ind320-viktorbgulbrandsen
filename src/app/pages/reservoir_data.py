import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.app.cached_data import get_fill
from src.data.bind import bind

#the areas of each kind with the names nve gives them
KINDS = {
    "Price areas": {
        "NO1": "NO1 South-east",
        "NO2": "NO2 South-west",
        "NO3": "NO3 Mid",
        "NO4": "NO4 North",
        "NO5": "NO5 West",
    },
    "Water regions": {
        "VASS1": "VASS1 South-east",
        "VASS2": "VASS2 West",
        "VASS3": "VASS3 Mid and north",
    },
    "Whole country": {
        "NO": "Norway",
    },
}

#the five numbers nve gives per area and week
NUMBERS = {
    "Fill level (%)": "fyllingsgrad",
    "Capacity (TWh)": "kapasitet_TWh",
    "Stored energy (TWh)": "fylling_TWh",
    "Fill level the week before (%)": "fyllingsgrad_forrige_uke",
    "Change from the week before (% points)": "endring_fyllingsgrad",
}

#these come as shares from 0 to 1 and are shown as percent
PERCENT = ["fyllingsgrad", "fyllingsgrad_forrige_uke", "endring_fyllingsgrad"]

st.title("Reservoir data")

st.write("This page shows how full the Norwegian hydropower reservoirs are week by week, as "
         "given by the Norwegian Water Resources and Energy Directorate (NVE). The fill level is "
         "the energy stored in the reservoirs as a share of what they can hold.")
st.write("Pick a kind of area, one of the five numbers NVE gives and the months to show. The "
         "plot has one line per area. The table has one row per area, with the same weeks as a "
         "small line chart.")

kind = st.radio("Kind of area", list(KINDS), horizontal=True)
number = st.selectbox("Number", list(NUMBERS))

values = get_fill(NUMBERS[number])

#one column per area and one row per week
table = pd.DataFrame()
for area, name in KINDS[kind].items():
    table[name] = bind(area, {"value": values})["value"]
if NUMBERS[number] in PERCENT:
    table = table * 100

#the slider goes over months and starts on the last five years
months = []
for period in table.index.to_period("M").unique():
    months.append(str(period))
start, end = st.select_slider("Months to show", options=months, value=(months[-60], months[-1]))
table = table.loc[start:end]

plot_tab, table_tab = st.tabs(["Plot", "Table"])

with plot_tab:
    fig = go.Figure()
    for name in table.columns:
        fig.add_scatter(x=table.index, y=table[name], name=name)
    fig.update_layout(xaxis_title="Week ending", yaxis_title=number, legend_title="Area")
    st.plotly_chart(fig)

with table_tab:
    rows = []
    for name in table.columns:
        row = {"Area": name}
        row["Newest week"] = table[name].iloc[-1]
        row[number] = table[name].tolist()
        rows.append(row)

    config = {
        "Newest week": st.column_config.NumberColumn(format="%.1f"),
        number: st.column_config.LineChartColumn(number),
    }
    st.dataframe(pd.DataFrame(rows), column_config=config, hide_index=True)
