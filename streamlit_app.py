"""The dashboard's home: navigation across the five screens.

Run it with:  streamlit run streamlit_app.py

Each screen is its own file in screens/. Every query lives in
dashboard/metrics.py and every chart is drawn with dashboard/charts.py.

Rule for a public app on a shared login: no box where a viewer can type SQL.
Filters (dropdowns, sliders, dates) pass values to the queries as parameters.
"""

import streamlit as st

from dashboard import db, style

st.set_page_config(page_title="Where should we buy in 2027?", layout="wide")

# Before any screen: a password that is still the placeholder stops here with
# a note saying what to do, and never reaches the server.
db.get_connection()

style.apply()

pages = [
    st.Page("screens/cover.py", title="The brief", default=True),
    st.Page("screens/overview.py", title="Overview"),
    st.Page("screens/market_pulse.py", title="Market pulse"),
    st.Page("screens/neighborhood_momentum.py", title="Neighborhood momentum"),
    st.Page("screens/property_premiums.py", title="Property premiums"),
    st.Page("screens/bulk_deals.py", title="Bulk deals"),
]

st.navigation(pages, position="top").run()
