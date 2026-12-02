"""Screen 1: Overview. One headline per brief question."""

import streamlit as st

from dashboard import charts, loaders

years = loaders.jan_sep_market().set_index("year")
now, before = years.loc[2026], years.loc[2025]
momentum = loaders.neighborhood_momentum()["momentum_group"].value_counts()
premiums = loaders.category_premiums(2026).sort_values("premium", ascending=False)
top = premiums.iloc[0]
bulk = loaders.bulk_share_jan_sep("all").set_index("year")["dollars_share"]

volume_change = now["volume_change"]
charts.takeaway(
    f"The market is {'still strengthening' if volume_change >= 0 else 'cooling'}: Jan–Sep 2026 "
    f"dollar volume is {'up' if volume_change >= 0 else 'down'} {abs(volume_change):.1%} on 2025."
)

charts.kpi_row([
    {"label": "Market direction", "value": now["median_price"], "kind": "money",
     "delta": now["median_change"], "delta_kind": "change", "versus": "vs Jan–Sep 2025",
     "note": f"Median sale price, Jan–Sep 2026 (2025: {charts.fmt(before['median_price'], 'money')}). "
             f"Dollar volume {charts.fmt(now['dollar_volume'], 'billions')}, "
             f"{charts.fmt(volume_change, 'change')} vs 2025."},
    {"label": "Neighborhood momentum", "value": f"{momentum.get('Gaining', 0)} Gaining", "kind": "text",
     "note": f"{momentum.get('Losing', 0)} Losing, {momentum.get('Mixed', 0)} Mixed, "
             f"of {int(momentum.sum())} eligible neighborhoods."},
    {"label": "Top premium", "value": top["category_name"], "kind": "text",
     "delta": top["premium"], "delta_kind": "change",
     "note": f"Highest median price over the market median, Jan–Sep 2026."},
    {"label": "Bulk share of dollars", "value": bulk.loc[2026], "kind": "percent",
     "delta": (bulk.loc[2026] - bulk.loc[2023]) * 100, "delta_kind": "points",
     "versus": "vs Jan–Sep 2023",
     "note": f"Jan–Sep 2023: {bulk.loc[2023]:.1%} of dollar volume."},
])

links = [
    ("screens/market_pulse.py", "See Market pulse"),
    ("screens/neighborhood_momentum.py", "See Neighborhood momentum"),
    ("screens/property_premiums.py", "See Property premiums"),
    ("screens/bulk_deals.py", "See Bulk deals"),
]
for column, (page, label) in zip(st.columns(len(links)), links):
    column.page_link(page, label=label)

charts.committee_sentence()
