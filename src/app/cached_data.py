import pandas as pd
import streamlit as st
from pymongo.errors import PyMongoError

from src.data.apis.norges_bank import fetch_rates
from src.data.apis.nve import fetch_reservoirs
from src.data.db.mongo import get_client, list_connections, load_flows, load_weather
from src.data.parsing.norges_bank import parse_rates
from src.data.parsing.nve import parse_reservoirs
from src.data.parsing.open_meteo import parse_weather


#one client for the whole app
@st.cache_resource
def connect():
    return get_client()


#nve publishes once a week so an hour old is fresh
@st.cache_data(ttl=3600, show_spinner="Fetching fill levels from NVE")
def get_reservoir_rows():
    return fetch_reservoirs()


#one fetch serves all five numbers
@st.cache_data(ttl=3600)
def get_fill(field="fyllingsgrad"):
    return parse_reservoirs(get_reservoir_rows(), field)


@st.cache_data(ttl=3600, show_spinner="Fetching exchange rates from Norges Bank")
def get_rates(currency, start, end):
    return parse_rates(fetch_rates(start=start, end=end), currency)


#one short message in place of a traceback when mongodb is out of reach
def stop_without_database(function):
    def guarded(*arguments):
        try:
            return function(*arguments)
        except PyMongoError:
            st.error("The database cannot be reached right now. "
                     "The pages on NVE and Norges Bank still work.")
            st.stop()
    return guarded


#stored weather does not change so it is kept without a limit
@stop_without_database
@st.cache_data(show_spinner="Reading weather from MongoDB")
def get_weather(area, year, variable):
    return parse_weather(load_weather(connect(), area, year), variable)


#hourly values for the outlier methods
@stop_without_database
@st.cache_data(show_spinner="Reading weather from MongoDB")
def get_weather_hours(area, year, variable):
    document = load_weather(connect(), area, year)
    return pd.Series(document[variable], index=pd.DatetimeIndex(document["time"]), name=variable)


#query only every ten minutes
@stop_without_database
@st.cache_data(ttl=600)
def get_connections():
    return list_connections(connect())


@stop_without_database
@st.cache_data(ttl=600, show_spinner="Reading flows from MongoDB")
def get_flows(connection):
    return load_flows(connect(), connection)
