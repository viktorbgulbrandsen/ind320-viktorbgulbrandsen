import json
from pathlib import Path

import pandas as pd
import requests
import streamlit as st
from pymongo.errors import PyMongoError

from src.data.apis.norges_bank import fetch_rates
from src.data.apis.nve import fetch_reservoirs
from src.data.apis.open_meteo import fetch_weather
from src.data.db.mongo import get_client, list_connections, load_flows, load_weather
from src.data.parsing.norges_bank import parse_rates
from src.data.parsing.nve import parse_reservoirs
from src.data.parsing.open_meteo import area_document, parse_weather

#the 50 points of each area as lon and lat
POINTS = json.loads((Path(__file__).parents[1] / "data" / "area_files" / "points_50.json").read_text())
VARIABLES = ["precipitation", "temperature_2m"]

#true makes the app use open-meteo alone
#false lets it fall back to the copy in mongodb
IF_API_ONLY = False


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


#open-meteo first as the task asks
#the stored copy when open-meteo does not answer
#one download per area serves both variables
#past weather does not change so it is kept without a limit
@st.cache_data(show_spinner="Fetching weather from Open-Meteo")
def weather_document(area, year):
    try:
        answers = fetch_weather(POINTS[area], f"{year}-01-01", f"{year}-12-31", VARIABLES)
        document = area_document(answers, area, VARIABLES)
        document["source"] = "open-meteo"
    except requests.RequestException:
        #no spare when the api is the only source
        if IF_API_ONLY:
            st.error("Open-Meteo does not answer right now.")
            st.stop()
        document = load_weather(connect(), area, year)
        document["source"] = "mongodb"
    return document


#say on the page where the weather came from
@stop_without_database
def show_weather_source(areas, year):
    stored = []
    for area in areas:
        if weather_document(area, year)["source"] == "mongodb":
            stored.append(area)
    if stored:
        st.caption(f"Open-Meteo did not answer for {', '.join(stored)}, so the copy stored in MongoDB is shown.")
    else:
        st.caption("Weather fetched from Open-Meteo.")


@stop_without_database
@st.cache_data
def get_weather(area, year, variable):
    return parse_weather(weather_document(area, year), variable)


#hourly values for the outlier methods
@stop_without_database
@st.cache_data
def get_weather_hours(area, year, variable):
    document = weather_document(area, year)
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
