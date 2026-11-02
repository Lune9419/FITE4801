"""Landing page. Run with: streamlit run app/Home.py"""

import streamlit as st

st.set_page_config(page_title="MPF Portfolio Recommendation")

st.title("Personalized MPF Portfolio Recommendation")
st.write(
    "Answer a short risk questionnaire, choose your MPF scheme, and see a fund "
    "allocation matched to your risk profile, compared with the scheme's "
    "Default Investment Strategy (DIS)."
)
st.info(
    "This is a decision-support and educational tool built for a university "
    "project. It is not regulated investment advice."
)
st.caption("Use the sidebar to move between pages.")
