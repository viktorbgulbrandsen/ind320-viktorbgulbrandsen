import requests

API = "https://data.norges-bank.no/api/data/EXR"


#daily spot rates in nok as csv text
def fetch_rates(currencies=("EUR", "USD"), start="2024-01-01", end="2024-12-31"):
    #the key is frequency then currencies then quote then tenor
    key = "B." + "+".join(currencies) + ".NOK.SP"
    params = {"format": "csv", "startPeriod": start, "endPeriod": end}
    response = requests.get(f"{API}/{key}", params=params)

    #a period with no days comes back as an xml error message
    if response.text.startswith("<?xml"):
        return ""
    response.raise_for_status()
    return response.text
