import json
from pathlib import Path

FILES = Path(__file__).resolve().parents[1] / "area_files"

#which nve shapes each area is made of
SHAPES = {
    "NO": ("budomraade", ["NO 1", "NO 2", "NO 3", "NO 4", "NO 5"]),
    "NO1": ("budomraade", ["NO 1"]),
    "NO2": ("budomraade", ["NO 2"]),
    "NO3": ("budomraade", ["NO 3"]),
    "NO4": ("budomraade", ["NO 4"]),
    "NO5": ("budomraade", ["NO 5"]),
    "VASS1": ("nve_region", ["RØ", "RS"]),
    "VASS2": ("nve_region", ["RV"]),
    "VASS3": ("nve_region", ["RM", "RN"]),
}


#one feature per area as a map draws it
def area_shapes(areas):
    features = []
    for area in areas:
        layer, codes = SHAPES[area]
        outlines = json.loads((FILES / f"{layer}.geojson").read_text(encoding="utf-8"))
        polygons = []
        for feature in outlines["features"]:
            if feature["properties"]["code"] in codes:
                polygons.append(feature["geometry"]["coordinates"])
        geometry = {"type": "MultiPolygon", "coordinates": polygons}
        features.append({"type": "Feature", "id": area, "geometry": geometry})
    return {"type": "FeatureCollection", "features": features}
