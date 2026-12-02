"""Screen 1: Overview. One headline per brief question."""

import streamlit as st

from dashboard import charts

st.title("Overview")

charts.committee_sentence()
