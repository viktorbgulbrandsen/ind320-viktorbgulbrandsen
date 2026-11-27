import os

import pandas as pd
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()


#uri from .env
#else from the streamlit secrets when running online
def get_client():
    uri = os.environ.get("MONGO_URI")
    if uri is None:
        import streamlit as st

        uri = st.secrets["mongo"]["uri"]
    #give up after five seconds when the database does not answer
    return MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000)


#names of the connections in the collection
def list_connections(client):
    collection = client["ind320"]["flows"]
    return sorted(collection.distinct("connection"))


#all flows of one connection both directions
def load_flows(client, connection):
    collection = client["ind320"]["flows"]
    rows = collection.find({"connection": connection}, {"_id": 0})
    columns = ["connection", "direction", "time", "quantity", "step_minutes"]
    return pd.DataFrame(list(rows), columns=columns)


#stored weather of one area and year
#none when it is not stored
def load_weather(client, area, year):
    collection = client["ind320"]["weather"]
    return collection.find_one({"_id": f"{area}_{year}"})
