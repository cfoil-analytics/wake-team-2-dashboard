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
    f"{charts.fmt(now['dollar_volume'], 'billions')} changed hands in Jan–Sep 2026, "
    f"{'up' if growing else 'down'} {abs(volume_change):.1%} on 2025: the market is "
    f"{'still growing, so buy selectively' if growing else 'cooling, so buy cautiously'}."
)

charts.stakes("Cornerstone is deciding where its 2027 buying budget goes. Start with the three lists below.")


def pick(name: str, where: str, figures: str) -> str:
    return f'<div class="pick"><b>{name}</b> <span>{where}</span><div>{figures}</div></div>'


def neighborhood_list(group: str) -> str:
    return "".join(
        pick(
            row.neighborhood_name, row.borough_name,
            f"Deals <b>{charts.fmt(row.deal_change, 'change')}</b> · "
            f"price <b>{charts.fmt(row.price_change, 'change')}</b><br>"
            f"<span>{row.deals_prior:,.0f} → {row.deals_latest:,.0f} deals</span>",
        )
        for row in metrics.momentum_shortlist(neighborhoods, group).itertuples()
    )


lean, pull, types = st.columns(3)
with lean, st.container(key="lean"):
    st.subheader("Lean in")
    st.caption("Deals and median price both up")
    st.markdown(neighborhood_list("Gaining"), unsafe_allow_html=True)
    st.page_link("screens/neighborhood_momentum.py", label="See all neighborhoods", icon=":material/arrow_forward:")
with pull, st.container(key="pull"):
    st.subheader("Pull back")
    st.caption("Deals and median price both down")
    st.markdown(neighborhood_list("Losing"), unsafe_allow_html=True)
    st.page_link("screens/neighborhood_momentum.py", label="See all neighborhoods", icon=":material/arrow_forward:")
with types, st.container(key="types"):
    st.subheader("Highest-priced property types")
    st.caption("Median price, Jan–Sep 2026, against the all-market median")
    st.markdown("".join(
        pick(
            row.category_name, "",
            f"<b>{charts.fmt(row.category_median, 'millions')}</b> · {charts.fmt(row.premium, 'change')}"
            .replace("$", "&#36;"),
        )
        for row in premiums.head(5).itertuples()
    ), unsafe_allow_html=True)
    st.page_link("screens/property_premiums.py", label="See all property types", icon=":material/arrow_forward:")

st.caption(
    "Lean in and Pull back compare Oct 2025–Sep 2026 with the 12 months before. "
    "They describe past trends, not a forecast."
)

st.subheader("The numbers behind it")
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
     "note": "Highest premium over the market median, Jan–Sep 2026."},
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
