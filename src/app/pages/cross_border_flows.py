import plotly.express as px
import streamlit as st

from src.app.cached_data import get_connections, get_flows
from src.app.theme import BLUE, ORANGE

#the two ends of each connection written out
NAMES = {
    "NO1-SE3": "NO1-SE3 · South-east Norway and Sweden",
    "NO2-DE": "NO2-DE · South-west Norway and Germany",
    "NO2-DK1": "NO2-DK1 · South-west Norway and Denmark",
    "NO2-GB": "NO2-GB · South-west Norway and Great Britain",
    "NO2-NL": "NO2-NL · South-west Norway and the Netherlands",
    "NO3-SE2": "NO3-SE2 · Mid Norway and Sweden",
    "NO4-FI": "NO4-FI · North Norway and Finland",
    "NO4-SE1": "NO4-SE1 · North Norway and Sweden",
    "NO4-SE2": "NO4-SE2 · North Norway and Sweden",
}

COLORS = {"export": ORANGE, "import": BLUE}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def connection_name(connection):
    return NAMES.get(connection, connection)


st.title("Cross-border electricity flows")

st.write("This page shows the electricity that crosses the Norwegian border, as given by the "
         "European Network of Transmission System Operators for Electricity (ENTSO-E). By "
         "cross-border electricity flows we mean the power running through a connection (e.g. "
         "NO1-SE3), as a mean over a period of 15 minutes or one hour, in megawatts. Export is "
         "defined over Norway, hence export is the flow out of Norway and import is the flow "
         "into Norway.")
st.write("The flows are fetched by the API of ENTSO-E, written to a Cassandra database with Spark "
         "and moved from there to MongoDB. They cover two years, from October 2024 to October "
         "2026, and the times are in UTC.")
st.write("Select a connection and a year. The pie will now show the energy that went in and out "
         "over that year, in gigawatt hours. Select one or more months, and the lines will show "
         "the mean flow per day in them.")

connections = get_connections()
if len(connections) == 0:
    st.info("No flows in the database yet.")
    st.stop()

left, right = st.columns([2, 1])
connection = left.selectbox("Connection", connections, format_func=connection_name)
flows = get_flows(connection)
years = sorted(flows["time"].dt.year.unique())
year = right.radio("Year", years, index=len(years) - 1, horizontal=True)
one = flows[flows["time"].dt.year == year]

#the first month the year has is picked from the start
have = sorted(one["time"].dt.month.unique())
picked = st.pills("Months", MONTHS, selection_mode="multi", default=[MONTHS[have[0] - 1]])

pie, lines = st.columns([1, 2])

with pie:
    #the data is mw so hourly mean then sum to mwh then divide to gwh
    hourly = one.set_index("time").groupby("direction")["quantity"].resample("1h").mean()
    totals = hourly.groupby("direction").sum() / 1000

    st.markdown(f"**Energy in {year}, in gigawatt hours**")
    fig = px.pie(values=totals.values, names=totals.index, color=totals.index,
                 color_discrete_map=COLORS)
    fig.update_traces(textinfo="value+percent", texttemplate="%{value:.0f} GWh<br>%{percent}")
    fig.update_layout(margin_t=20, legend_orientation="h")
    st.plotly_chart(fig, key="pie")

with lines:
    numbers = []
    for name in picked:
        numbers.append(MONTHS.index(name) + 1)

    st.markdown("**Mean flow per day, in megawatts**")
    chosen = one[one["time"].dt.month.isin(numbers)]
    if len(chosen) == 0:
        st.info("No data for the chosen months.")
    else:
        #daily means since hourly values over whole months are a solid wall
        mean = chosen.set_index("time").groupby("direction")["quantity"].resample("1D").mean()
        mean = mean.reset_index()
        labels = {"time": "Date (UTC)", "quantity": "Flow (MW)", "direction": "Direction"}
        fig = px.line(mean, x="time", y="quantity", color="direction", color_discrete_map=COLORS,
                      labels=labels)
        fig.update_layout(margin_t=40, legend_orientation="h", legend_y=1.1, legend_title="")
        st.plotly_chart(fig, key="lines")
