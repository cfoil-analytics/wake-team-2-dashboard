"""The cover page: the database's name and the stakeholder brief, word for word."""

from pathlib import Path

import streamlit as st

brief = (Path(__file__).resolve().parent.parent / "brief.md").read_text(encoding="utf-8")

st.caption("CORNERSTONE PROPERTY GROUP · DATABASE: cornerstone")
st.page_link("screens/overview.py", label="Go to the recommendation", icon=":material/arrow_forward:")
with st.container(border=True):
    st.markdown(brief)
