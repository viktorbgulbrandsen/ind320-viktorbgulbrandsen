import pandas as pd

from src.data.bindings import Bindings

#these add up over a week
#the rest is averaged
SUMMED = ["precipitation"]


#the mean over the points for every hour
#the same shape as the stored document
def area_document(answers, region, variables):
    time = pd.to_datetime(answers[0]["hourly"]["time"], unit="s")
    document = {"region": region, "time": list(time.to_pydatetime())}
    for variable in variables:
        rows = [answer["hourly"][variable] for answer in answers]
        document[variable] = pd.DataFrame(rows).mean().tolist()
    return document


#stored weather of one area and one variable : one number per bindings
def parse_weather(document, variable):
    #mongodb gives utc without label
    series = pd.Series(document[variable], index=document["time"]).tz_localize("UTC")

    #impose no hour twice
    if series.index.has_duplicates:
        raise ValueError("a weather hour comes twice")
    #impose one hour between times
    steps = series.index.to_series().diff().dropna()
    if (steps != pd.Timedelta(hours=1)).any():
        raise ValueError("weather times are not one hour apart")

    #week by norwegian clock
    local = series.tz_convert("Europe/Oslo")

    #the hours of each week first
    hours = {}
    for time, value in local.items():
        year, week, day = time.isocalendar()
        bindings = Bindings(document["region"], year, week)
        hours.setdefault(bindings, []).append(value)

    #then one number per week
    weather = {}
    for bindings, values in hours.items():
        if variable in SUMMED:
            weather[bindings] = sum(values)
        else:
            weather[bindings] = sum(values) / len(values)
    return weather
