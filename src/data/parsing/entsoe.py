from src.data.bindings import Bindings


#one direction of a connection : one column by utc time
def flow_series(flows, direction, column="quantity"):
    one = flows[flows["direction"] == direction]
    #mongodb gives no order
    series = one.set_index("time")[column].sort_index()
    #mongodb gives utc without label
    return series.tz_localize("UTC")


#one direction in mw and its steps in minutes : gwh per bindings
def parse_flow(area, series, steps):
    #impose no time twice
    if series.index.has_duplicates:
        raise ValueError("a flow time comes twice")
    #impose a step of 15 or 60 minutes
    if not steps.isin([15, 60]).all():
        raise ValueError("a flow step is not 15 or 60 minutes")
    #impose no hole : the gap to the next time is the step
    gaps = series.index.to_series().diff().dropna()
    minutes = gaps.dt.total_seconds() / 60
    if (minutes.to_numpy() != steps.to_numpy()[:-1]).any():
        raise ValueError("a gap between flow times is not the step")

    #week by norwegian clock
    local = series.tz_convert("Europe/Oslo")

    gwh = {}
    for time, mw, step in zip(local.index, local, steps):
        year, week, day = time.isocalendar()
        bindings = Bindings(area, year, week)
        #mw for a step is mw times its hours in mwh
        gwh[bindings] = gwh.get(bindings, 0) + mw * step / 60 / 1000
    return gwh
