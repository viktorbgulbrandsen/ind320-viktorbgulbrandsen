import requests

API = "https://archive-api.open-meteo.com/v1/archive"


#hourly era5 weather at each point as open-meteo sends it
def fetch_weather(points, start, end, variables):
    latitudes = []
    longitudes = []
    for lon, lat in points:
        latitudes.append(f"{lat:.5f}")
        longitudes.append(f"{lon:.5f}")

    params = {
        "latitude": ",".join(latitudes),
        "longitude": ",".join(longitudes),
        "start_date": start,
        "end_date": end,
        "models": "era5",
        "hourly": ",".join(variables),
        "timezone": "GMT",
        "timeformat": "unixtime",
        "wind_speed_unit": "ms",
    }
    #a slow answer counts as no answer
    response = requests.get(API, params=params, timeout=30)
    response.raise_for_status()

    #one point gives a dict and several give a list
    answer = response.json()
    if isinstance(answer, dict):
        answer = [answer]
    return answer
