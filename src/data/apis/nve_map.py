import requests

SERVER = "https://kart.nve.no/enterprise/rest/services"

#the path of each layer on nve's map server
#and the field that names its shapes
LAYERS = {
    "budomraade": ("Nettomraader/MapServer/0", "budomr"),
    "nve_region": ("Mapservices/Administrasjon2/MapServer/0", "REGION"),
    "norge_n5000": ("Mapservices/Administrasjon2/MapServer/11", "OBJTYPE"),
}


#one map layer as the geojson text nve sends
def fetch_layer(layer):
    path, field = LAYERS[layer]
    params = {"where": "1=1", "outFields": field, "returnGeometry": "true", "outSR": 25833,
              "f": "geojson"}
    response = requests.get(f"{SERVER}/{path}/query", params=params)
    response.raise_for_status()
    return response.text
