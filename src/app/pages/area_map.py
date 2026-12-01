import pandas as pd
import pydeck as pdk
import streamlit as st

from src.app.area_names import KINDS
from src.app.cached_data import get_fill, get_weather, show_weather_source
from src.app.theme import ORANGE, SCALE
from src.data.bindings import Bindings
from src.data.parsing.area_shapes import area_shapes

#what the areas can be coloured by
NUMBERS = ["Fill level (%)", "Precipitation per week (mm)", "Mean temperature per week (°C)"]
WEATHER = {
    "Precipitation per week (mm)": "precipitation",
    "Mean temperature per week (°C)": "temperature_2m",
}


#a colour of the scale as red green blue and how see-through it is
def shade(value, low, high):
    step = 0
    if high > low:
        step = int(9 * (value - low) / (high - low))
    colour = SCALE[step].lstrip("#")
    return [int(colour[0:2], 16), int(colour[2:4], 16), int(colour[4:6], 16), 170]


st.title("Area map")

st.write("This page shows the areas of the reservoir statistics on a map, coloured by one number "
         "for one week. The outlines are from NVE. The number is the fill level from NVE, or the "
         "weather computed by the ERA5 model, with precipitation summed and temperature averaged "
         "over the week.")
st.write("The map is drawn with pydeck. The outlines are stored as GeoJSON with one shape per "
         "area, and each shape is coloured from light to dark blue by its number.")
st.write("First select an area type, what to colour by and a week. Then click an area on the "
         "map. Its outline gets thicker, and the area and the week follow you to the other "
         "pages.")

#the same pick of area type as on the other pages
st.session_state.setdefault("kind", "Price areas")
st.session_state.setdefault("area", "NO3")
kinds = list(KINDS)
kind = st.radio("Kind of area", kinds, index=kinds.index(st.session_state["kind"]), horizontal=True)
st.session_state["kind"] = kind
names = KINDS[kind]
number = st.radio("Colour by", NUMBERS, horizontal=True)

#one number per area and week
values = {}
for area in names:
    if number in WEATHER:
        values[area] = get_weather(area, 2024, WEATHER[number])
    else:
        values[area] = get_fill()
if number in WEATHER:
    show_weather_source(list(names), 2024)

#the weeks every area has a number for
weeks = []
for bindings in values[list(names)[0]]:
    if bindings.area == list(names)[0]:
        weeks.append(bindings.sunday())
weeks = sorted(weeks)
week = weeks[-1]
if st.session_state.get("week") in weeks:
    week = st.session_state["week"]
week = st.select_slider("Week ending", options=weeks, value=week)
st.session_state["week"] = week
year, week_number, day = week.isocalendar()

shown = {}
for area in names:
    shown[area] = values[area][Bindings(area, year, week_number)]
    if number == "Fill level (%)":
        shown[area] = shown[area] * 100
low = 0 if number == "Fill level (%)" else min(shown.values())
high = 100 if number == "Fill level (%)" else max(shown.values())

#each shape carries its number and its colour
shapes = area_shapes(list(names))
for feature in shapes["features"]:
    area = feature["id"]
    feature["properties"] = {"area": area, "name": names[area], "value": round(shown[area], 1),
                             "fill": shade(shown[area], low, high)}

#a second layer draws a thick outline around the picked area
picked = [feature for feature in shapes["features"] if feature["id"] == st.session_state["area"]]
outline = {"type": "FeatureCollection", "features": picked}

#a new layer name after each click so streamlit forgets its own selection
st.session_state.setdefault("clicks", 0)
layer = f"areas {st.session_state['clicks']}"
areas = pdk.Layer("GeoJsonLayer", shapes, id=layer, pickable=True, stroked=True, filled=True,
                  get_fill_color="properties.fill", get_line_color=[9, 49, 66],
                  line_width_min_pixels=1, line_width_max_pixels=1, auto_highlight=True)
orange = [int(ORANGE[1:3], 16), int(ORANGE[3:5], 16), int(ORANGE[5:7], 16)]
thick = pdk.Layer("GeoJsonLayer", outline, id="picked", pickable=False, stroked=True,
                  filled=False, get_line_color=orange, line_width_min_pixels=4,
                  line_width_max_pixels=4)
view = pdk.ViewState(latitude=64.5, longitude=17, zoom=3.7)
deck = pdk.Deck(layers=[areas, thick], initial_view_state=view, map_style="light",
                tooltip={"text": "{name}\n{value}"})
event = st.pydeck_chart(deck, height=600, key="map", on_select="rerun",
                        selection_mode="single-object")

#a click on a shape picks that area for every page
clicked = event.selection.objects.get(layer, [])
if clicked:
    st.session_state["area"] = clicked[0]["properties"]["area"]
    st.session_state["clicks"] += 1
    st.rerun()

if st.session_state["area"] in names:
    st.metric(f"{names[st.session_state['area']]}, {number}",
              f"{shown[st.session_state['area']]:.1f}")

table = pd.DataFrame({"Area": [names[area] for area in names],
                      number: [round(shown[area], 1) for area in names]})
st.dataframe(table, hide_index=True)
