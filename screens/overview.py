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
deals_change = now["deals"] / before["deals"] - 1
charts.takeaway(
    f"Jan–Sep 2026 vs 2025: sales dollars {'up' if growing else 'down'} {abs(volume_change):.1%}, "
    f"number of sales {'up' if deals_change >= 0 else 'down'} {abs(deals_change):.1%}: "
    f"buy {'selectively' if growing else 'cautiously'}."
)

low = premiums.iloc[-1]
lean_rows = metrics.momentum_shortlist(neighborhoods, "Gaining")
pull_rows = metrics.momentum_shortlist(neighborhoods, "Losing")
lean, pull = lean_rows["neighborhood_name"], pull_rows["neighborhood_name"]
leader = boroughs.iloc[0]
leader_share = leader["bulk_dollars"] / boroughs["bulk_dollars"].sum()

cards = [
    ("market", "screens/market_pulse.py", "Open",
     {"label": "Market direction", "value": now["median_price"], "kind": "money",
      "delta": now["median_change"], "delta_kind": "change", "versus": "vs Jan–Sep 2025"},
     [f"Sales dollars {'up' if growing else 'down'} {abs(volume_change):.1%} to "
      f"{charts.fmt(now['dollar_volume'], 'billions')}",
      f"Typical price {charts.fmt(before['median_price'], 'money')} → {charts.fmt(now['median_price'], 'money')}",
      "Still growing: buy selectively" if growing else "Cooling: buy cautiously"]),
    ("momentum", "screens/neighborhood_momentum.py", "Open",
     {"label": "Neighborhood momentum", "value": f"{momentum.get('Gaining', 0)} Gaining", "kind": "text"},
     [f"Lean in: {', '.join(lean.head(2))}",
      f"Pull back: {', '.join(pull.head(2))}"]),
    ("premium", "screens/property_premiums.py", "Open",
     {"label": "Top premium", "value": top["category_name"], "kind": "text",
      "delta": top["premium"], "delta_kind": "change"},
     [f"{top['category_name']} sell {top['premium']:.0%} above typical",
      f"{low['category_name']} sell {abs(low['premium']):.0%} below",
      "Whole buildings cost more partly because they are bigger",
      "A higher price does not mean higher profit"]),
    ("bulk", "screens/bulk_deals.py", "Open",
     {"label": "Bulk share of dollars", "value": bulk.loc[2026], "kind": "percent",
      "delta": (bulk.loc[2026] - bulk.loc[2023]) * 100, "delta_kind": "points", "versus": "vs 2023"},
     [f"{bulk.loc[2026]:.1%} of dollars, {'up' if bulk.loc[2026] >= bulk.loc[2023] else 'down'} "
      f"from {bulk.loc[2023]:.1%} in 2023",
      f"{'Up' if bulk.loc[2026] >= bulk.loc[2025] else 'Down'} from {bulk.loc[2025]:.1%} in 2025",
      f"{leader['borough_name']} holds {leader_share:.0%} of bulk money since 2023"]),
]

# Each whole box is a link to its page (see dashboard/style.py).
for column, (key, page, link, tile, bullets) in zip(st.columns(4), cards):
    with column, st.container(key=f"card_{key}"):
        charts.kpi_row([tile])
        if key == "momentum":
            st.markdown(f"**{momentum.get('Losing', 0)} Losing**")
        st.markdown("\n".join(f"- {line}" for line in bullets).replace("$", "\\$"))
        st.page_link(page, label=link, icon=":material/arrow_forward:")


def evidence(rows) -> str:
    return "\n".join(f"- **{r.neighborhood_name}**" for r in rows.head(3).itertuples())


st.subheader("Recommendation: neighborhoods")
for column, title, rows in zip(st.columns(2), ("Put more money into", "Pull back from"), (lean_rows, pull_rows)):
    with column, st.container(border=True, key=f"rec_hood_{title[:4]}"):
        st.markdown(f"**{title}**\n\n{evidence(rows)}")
st.caption("Only neighborhoods with at least 100 sales in each of the two years are recommended.")

st.subheader("Recommendation: property types")
types = loaders.category_momentum()
for column, title, group in zip(st.columns(2), ("Pursue", "Pull back from"), ("Gaining", "Losing")):
    rows = types[types["momentum_group"] == group].sort_values("price_change", ascending=group == "Losing")
    lines = "\n".join(f"- **{r.category_name}**" for r in rows.itertuples()) or "- No property type meets the rule."
    with column, st.container(border=True, key=f"rec_type_{title[:4]}"):
        st.markdown(f"**{title}**\n\n{lines}")
st.caption("Jan–Sep 2026 against Jan–Sep 2025: pursue where sales and typical price both rose, "
           "pull back where both fell.")

st.caption("Past trends, not a forecast. Neighborhoods compare Oct 2025–Sep 2026 with the year before.")

charts.committee_sentence()
