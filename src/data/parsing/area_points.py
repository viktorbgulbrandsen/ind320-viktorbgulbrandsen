import geopandas as gpd
import numpy as np
import pandas as pd
import shapely


#a map layer from nve as shapes in utm
def read_layer(text):
    shapes = gpd.read_file(text)
    return shapes.set_crs(25833, allow_override=True)


#the outline of an area cut to land so no point ends up in the sea
def area_outline(shapes, field, codes, cover):
    land = cover[cover["OBJTYPE"] != "Havflate"].union_all()
    together = shapes[shapes[field].isin(codes)].union_all()
    shape = shapely.make_valid(together.intersection(land))
    #the cut leaves stray lines and points along the borders
    polygons = [part for part in shapely.get_parts(shape) if part.geom_type == "Polygon"]
    shape = shapely.union_all(polygons)
    return gpd.GeoSeries([shape], crs=25833).to_crs(4326).iloc[0]


#the same seed gives the same points
def draw_points(shape, n, seed):
    #drawn in an equal area projection since lon and lat would crowd the north
    lonlat = gpd.GeoSeries([shape], crs=4326)
    equal_area = lonlat.to_crs(3035)
    xmin, ymin, xmax, ymax = equal_area.iloc[0].bounds
    rng = np.random.default_rng(seed)

    kept = []
    found = 0
    while found < n:
        x = rng.uniform(xmin, xmax, 4 * n)
        y = rng.uniform(ymin, ymax, 4 * n)
        points = gpd.GeoSeries(gpd.points_from_xy(x, y), crs=3035)
        points = points.to_crs(4326)
        lon = points.x.to_numpy()
        lat = points.y.to_numpy()
        inside = shapely.contains_xy(shape, lon, lat)
        kept.append(pd.DataFrame({"lon": lon[inside], "lat": lat[inside]}))
        found += inside.sum()
    points = pd.concat(kept)
    points = points.head(n)
    return points.reset_index(drop=True)
