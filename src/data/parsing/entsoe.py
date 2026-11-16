import pandas as pd

from src.data.bindings import Bindings


#one direction of a connection : mw by utc time
def flow_series(flows, direction):
    one = flows[flows["direction"] == direction]
    #mongodb gives no order
    series = one.set_index("time")["quantity"].sort_index()
    #mongodb gives utc without label
    return series.tz_localize("UTC")


#one direction in mw : gwh per bindings
def parse_flow(area, series):
    #impose no time twice
    if series.index.has_duplicates:
        raise ValueError("a flow time comes twice")
    #impose 15 minutes between times
    steps = series.index.to_series().diff().dropna()
    if (steps != pd.Timedelta(minutes=15)).any():
        raise ValueError("flow times are not 15 minutes apart")

    #week by norwegian clock
    local = series.tz_convert("Europe/Oslo")

    gwh = {}
    for time, mw in local.items():
        year, week, day = time.isocalendar()
        bindings = Bindings(area, year, week)
        #mw for 15 minutes is mw / 4 in mwh
        gwh[bindings] = gwh.get(bindings, 0) + mw / 4 / 1000
    return gwh
