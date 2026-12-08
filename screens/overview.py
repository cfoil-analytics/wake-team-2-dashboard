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

volume_change = now["volume_change"]
growing = volume_change >= 0
charts.takeaway(
    f"Jan–Sep 2026 sales {'up' if growing else 'down'} {abs(volume_change):.1%} to "
    f"{charts.fmt(now['dollar_volume'], 'billions')}: buy {'selectively' if growing else 'cautiously'}."
)

charts.kpi_row([
    {"label": "Market direction", "value": now["median_price"], "kind": "money",
     "delta": now["median_change"], "delta_kind": "change", "versus": "vs Jan–Sep 2025",
     "note": f"Typical price. 2025: {charts.fmt(before['median_price'], 'money')}"},
    {"label": "Neighborhood momentum", "value": f"{momentum.get('Gaining', 0)} Gaining", "kind": "text",
     "note": f"{momentum.get('Losing', 0)} Losing"},
    {"label": "Top premium", "value": top["category_name"], "kind": "text",
     "delta": top["premium"], "delta_kind": "change", "note": "Above the typical price"},
    {"label": "Bulk share of dollars", "value": bulk.loc[2026], "kind": "percent",
     "delta": (bulk.loc[2026] - bulk.loc[2023]) * 100, "delta_kind": "points",
     "versus": "vs 2023", "note": f"2023: {bulk.loc[2023]:.1%}"},
])


def pick(name: str, figure: str, detail: str = "") -> str:
    return f'<div class="pick" title="{detail}"><b>{name}</b><div>{figure}</div></div>'


def neighborhood_list(group: str) -> str:
    return "".join(
        pick(
            row.neighborhood_name,
            f"Sales {charts.fmt(row.deal_change, 'change')} · price {charts.fmt(row.price_change, 'change')}",
            f"{row.borough_name}: {row.deals_prior:,.0f} → {row.deals_latest:,.0f} deals",
        )
        for row in metrics.momentum_shortlist(neighborhoods, group).itertuples()
    )


lean, pull, types = st.columns(3)
with lean, st.container(key="lean"):
    st.subheader("Lean in")
    st.markdown(neighborhood_list("Gaining"), unsafe_allow_html=True)
    st.page_link("screens/neighborhood_momentum.py", label="See all", icon=":material/arrow_forward:")
with pull, st.container(key="pull"):
    st.subheader("Pull back")
    st.markdown(neighborhood_list("Losing"), unsafe_allow_html=True)
    st.page_link("screens/neighborhood_momentum.py", label="See all", icon=":material/arrow_forward:")
with types, st.container(key="types"):
    st.subheader("Highest-priced property types")
    st.markdown("".join(
        pick(
            row.category_name,
            f"{charts.fmt(row.category_median, 'millions')} typical price".replace("$", "&#36;"),
        )
        for row in premiums.head(5).itertuples()
    ), unsafe_allow_html=True)
    st.page_link("screens/property_premiums.py", label="See all", icon=":material/arrow_forward:")

st.caption(
    "Lean in and Pull back compare Oct 2025–Sep 2026 with the 12 months before. "
    "They describe past trends, not a forecast."
)

charts.committee_sentence()
