import streamlit as st

from mpf.config import load_settings

st.title("Scheme Selection")

names = load_settings()["schemes"]["names"]
scheme = st.selectbox(
    "Your MPF scheme", options=list(names), format_func=names.get, key="scheme"
)
st.write("Recommendations use only funds within the selected scheme.")
