"""Screen 1: Overview. The recommendation first, then the numbers behind it."""

import pandas as pd
import streamlit as st

from dashboard import charts, loaders, metrics

years = loaders.jan_sep_market().set_index("year")
now, before = years.loc[2026], years.loc[2025]
neighborhoods = loaders.neighborhood_momentum()
momentum = neighborhoods["momentum_group"].value_counts()
premiums = loaders.category_premiums(2026).sort_values("premium", ascending=False)
top = premiums.iloc[0]
bulk = loaders.bulk_share_jan_sep("all").set_index("year")["dollars_share"]

volume_change = now["volume_change"]
growing = volume_change >= 0
charts.takeaway(
    f"Jan–Sep 2026 sales {'up' if growing else 'down'} {abs(volume_change):.1%} to "
    f"{charts.fmt(now['dollar_volume'], 'billions')}: buy {'selectively' if growing else 'cautiously'}."
)

charts.kpi_row([
    {"label": "Market direction", "value": now["median_price"], "kind": "money",
     "delta": now["median_change"], "delta_kind": "change", "versus": "vs Jan–Sep 2025",
     "note": f"2025: {charts.fmt(before['median_price'], 'money')}"},
    {"label": "Neighborhood momentum", "value": f"{momentum.get('Gaining', 0)} Gaining", "kind": "text",
     "note": f"{momentum.get('Losing', 0)} Losing"},
    {"label": "Top premium", "value": top["category_name"], "kind": "text",
     "delta": top["premium"], "delta_kind": "change"},
    {"label": "Bulk share of dollars", "value": bulk.loc[2026], "kind": "percent",
     "delta": (bulk.loc[2026] - bulk.loc[2023]) * 100, "delta_kind": "points",
     "versus": "vs 2023", "note": f"2023: {bulk.loc[2023]:.1%}"},
])


# The confirmed top five of each group, then drawn as one picture.
lean = metrics.momentum_shortlist(neighborhoods, "Gaining")
pull = metrics.momentum_shortlist(neighborhoods, "Losing")
picks = pd.concat([lean, pull])

st.subheader("Lean into the blue, pull back from the red")
charts.show(charts.two_changes(
    picks, "neighborhood_name", ("price_change", "Price change"), ("deal_change", "Sales change"),
))
st.page_link("screens/neighborhood_momentum.py", label="See all neighborhoods", icon=":material/arrow_forward:")
st.caption("Past trends (Oct 2025–Sep 2026 vs the year before), not a forecast.")

charts.committee_sentence()
