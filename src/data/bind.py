import pandas as pd


#sources side by side for one area : one row per week
def bind(area, sources):
    table = {}
    for name, values in sources.items():
        #a source without this area holds for the whole country
        areas = set()
        for bindings in values:
            areas.add(bindings.area)
        use = area
        if area not in areas:
            use = "NO"

        column = {}
        for bindings, value in values.items():
            if bindings.area == use:
                column[bindings.sunday()] = value
        table[name] = column

    table = pd.DataFrame(table).sort_index()
    table.index = pd.to_datetime(table.index)
    return table
