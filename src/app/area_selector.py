import streamlit as st

from src.app.area_names import KINDS


#the pick is kept in the session so it follows the user to the other pages
def choose_area():
    st.session_state.setdefault("kind", "Price areas")
    st.session_state.setdefault("area", "NO3")

    kinds = list(KINDS)
    kind = st.radio("Kind of area", kinds, index=kinds.index(st.session_state["kind"]),
                    horizontal=True)
    names = KINDS[kind]
    areas = list(names)
    index = 0
    if st.session_state["area"] in areas:
        index = areas.index(st.session_state["area"])
    area = st.radio("Area", areas, index=index, horizontal=True, format_func=names.get)

    st.session_state["kind"] = kind
    st.session_state["area"] = area
    return area
