from src.data.bindings import Bindings

#nve area type and number : our area
NVE_AREAS = {
    ("NO", 0): "NO",
    ("EL", 1): "NO1",
    ("EL", 2): "NO2",
    ("EL", 3): "NO3",
    ("EL", 4): "NO4",
    ("EL", 5): "NO5",
    ("VASS", 1): "VASS1",
    ("VASS", 2): "VASS2",
    ("VASS", 3): "VASS3",
}


#rows from nve : one number per bindings
def parse_reservoirs(rows, field="fyllingsgrad"):
    fill = {}
    for row in rows:
        area = NVE_AREAS[row["omrType"], row["omrnr"]]
        bindings = Bindings(area, row["iso_aar"], row["iso_uke"])
        if bindings in fill:
            raise ValueError(f"{bindings} comes twice")
        fill[bindings] = row[field]
    return fill
