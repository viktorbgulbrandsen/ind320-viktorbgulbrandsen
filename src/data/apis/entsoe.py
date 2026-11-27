import os

from dotenv import load_dotenv
from entsoe import EntsoePandasClient

load_dotenv()


#flow one way between two areas in mw
def fetch_flows(out_area, in_area, start, end):
    client = EntsoePandasClient(api_key=os.environ["ENTSOE_API_KEY"])
    return client.query_crossborder_flows(out_area, in_area, start=start, end=end)
