"""Screen 1: Overview. The recommendation first, then the numbers behind it."""

import streamlit as st

from dashboard import charts, loaders, metrics

years = loaders.jan_sep_market().set_index("year")
now, before = years.loc[2026], years.loc[2025]
neighborhoods = loaders.neighborhood_momentum()
momentum = neighborhoods["momentum_group"].value_counts()
premiums = loaders.category_premiums(2026).sort_values("premium", ascending=False)
top = premiums.iloc[0]
bulk = loaders.bulk_share_jan_sep("all").set_index("year")["dollars_share"]
boroughs = loaders.bulk_dollars_by_borough("all").sort_values("bulk_dollars", ascending=False)

volume_change = now["volume_change"]
growing = volume_change >= 0
charts.takeaway(
    f"Jan–Sep 2026 sales {'up' if growing else 'down'} {abs(volume_change):.1%} to "
    f"{charts.fmt(now['dollar_volume'], 'billions')}: buy {'selectively' if growing else 'cautiously'}."
)

low = premiums.iloc[-1]
lean = metrics.momentum_shortlist(neighborhoods, "Gaining")["neighborhood_name"]
pull = metrics.momentum_shortlist(neighborhoods, "Losing")["neighborhood_name"]
leader = boroughs.iloc[0]
leader_share = leader["bulk_dollars"] / boroughs["bulk_dollars"].sum()

cards = [
    ("market", "screens/market_pulse.py", "Open Market pulse",
     {"label": "Market direction", "value": now["median_price"], "kind": "money",
      "delta": now["median_change"], "delta_kind": "change", "versus": "vs Jan–Sep 2025"},
     [f"Sales dollars {'up' if growing else 'down'} {abs(volume_change):.1%} to "
      f"{charts.fmt(now['dollar_volume'], 'billions')}",
      f"Typical price {charts.fmt(before['median_price'], 'money')} → {charts.fmt(now['median_price'], 'money')}",
      "Still growing: buy selectively" if growing else "Cooling: buy cautiously"]),
    ("momentum", "screens/neighborhood_momentum.py", "Open Neighborhoods",
     {"label": "Neighborhood momentum", "value": f"{momentum.get('Gaining', 0)} Gaining", "kind": "text"},
     [f"Lean in: {', '.join(lean.head(2))}",
      f"Pull back: {', '.join(pull.head(2))}",
      f"{momentum.get('Gaining', 0)} Gaining, {momentum.get('Losing', 0)} Losing"]),
    ("premium", "screens/property_premiums.py", "Open Property types",
     {"label": "Top premium", "value": top["category_name"], "kind": "text",
      "delta": top["premium"], "delta_kind": "change"},
     [f"{top['category_name']} sell {top['premium']:.0%} above typical",
      f"{low['category_name']} sell {abs(low['premium']):.0%} below",
      "A higher price does not mean higher profit"]),
    ("bulk", "screens/bulk_deals.py", "Open Bulk deals",
     {"label": "Bulk share of dollars", "value": bulk.loc[2026], "kind": "percent",
      "delta": (bulk.loc[2026] - bulk.loc[2023]) * 100, "delta_kind": "points", "versus": "vs 2023"},
     [f"{bulk.loc[2026]:.1%} of dollars, {'up' if bulk.loc[2026] >= bulk.loc[2023] else 'down'} "
      f"from {bulk.loc[2023]:.1%} in 2023",
      f"{leader['borough_name']} holds {leader_share:.0%} of bulk money since 2023"]),
]

# Each whole box is a link to its page (see dashboard/style.py).
for column, (key, page, link, tile, bullets) in zip(st.columns(4), cards):
    with column, st.container(key=f"card_{key}"):
        charts.kpi_row([tile])
        st.markdown("\n".join(f"- {line}" for line in bullets).replace("$", "\\$"))
        st.page_link(page, label=link, icon=":material/arrow_forward:")

st.caption("Past trends, not a forecast. Neighborhoods compare Oct 2025–Sep 2026 with the year before.")

charts.committee_sentence()
