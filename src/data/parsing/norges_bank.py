import csv
import io
from datetime import date

from src.data.bindings import Bindings


#csv text from norges bank : mean nok per unit per bindings
def parse_rates(text, currency):
    #the days of each week first
    days = {}
    seen = set()
    for row in csv.DictReader(io.StringIO(text), delimiter=";"):
        if row["BASE_CUR"] != currency:
            continue
        #impose no date twice
        if row["TIME_PERIOD"] in seen:
            raise ValueError(f"{currency} {row['TIME_PERIOD']} comes twice")
        seen.add(row["TIME_PERIOD"])

        year, week, day = date.fromisoformat(row["TIME_PERIOD"]).isocalendar()
        bindings = Bindings("NO", year, week)
        days.setdefault(bindings, []).append(float(row["OBS_VALUE"]))

    #then one number per week
    rates = {}
    for bindings, values in days.items():
        rates[bindings] = sum(values) / len(values)
    return rates
