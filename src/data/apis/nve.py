import requests

API = "https://biapi.nve.no/magasinstatistikk/api/Magasinstatistikk"


#get full json
def fetch_reservoirs():
    response = requests.get(f"{API}/HentOffentligData")
    response.raise_for_status()
    return response.json()


#list of areas
def fetch_areas():
    response = requests.get(f"{API}/HentOmråder")
    response.raise_for_status()
    return response.json()
