"""Screen 5: Bulk deals (questions 10-12)."""

import pandas as pd
import streamlit as st

from dashboard import charts, loaders

BUNDLES = {
    "All bulk deals": ("all", "bulk deals of all sizes"),
    "Small bundles (2–5)": ("small", "small bundles (2–5 properties)"),
    "Large bundles (6+)": ("large", "large bundles (6 or more properties)"),
}
# The toggle sits above the question 10 chart, lower than the tiles that use
# it, so its value is read from the session before the widget is drawn.
choice = st.session_state.get("bulk_bundle", "All bulk deals")
bundle, bundle_words = BUNDLES[choice]
Scope = bundle_words[:1].upper() + bundle_words[1:]

quarters = loaders.bulk_share_by_quarter(bundle)
years = loaders.bulk_share_jan_sep(bundle)
boroughs = loaders.bulk_dollars_by_borough(bundle)
categories = loaders.bulk_dollars_by_category(bundle)
if quarters.empty or years.empty or boroughs.empty:
    st.radio("Bundle size", list(BUNDLES), horizontal=True, key="bulk_bundle")
    charts.nothing_to_show("this bundle size")
    charts.committee_sentence()
    st.stop()
first, last = quarters.iloc[0], quarters.iloc[-1]
total = float(boroughs["bulk_dollars"].sum())


def moved(change: float) -> str:
    return "rose" if change >= 0 else "fell"


charts.takeaway(
    f"Bulk deals are a small share of deals but a larger share of "
    f"dollars in {last['quarter']}."
    if last["dollars_share"] > last["deals_share"] else
    f"Bulk deals are {last['deals_share']:.1%} of deals and {last['dollars_share']:.1%} of dollars "
    f"in {last['quarter']}."
)

charts.stakes("A bulk deal is one sale covering several properties. A few huge ones can swing the totals, so we count each only once.")

charts.kpi_row([
    {"label": f"Bulk share of deals, {last['quarter']}", "value": last["deals_share"], "kind": "percent",
     "delta": (last["deals_share"] - first["deals_share"]) * 100, "delta_kind": "points",
     "versus": f"vs {first['quarter']} ({first['deals_share']:.1%})"},
    {"label": f"Bulk share of dollars, {last['quarter']}", "value": last["dollars_share"], "kind": "percent",
     "delta": (last["dollars_share"] - first["dollars_share"]) * 100, "delta_kind": "points",
     "versus": f"vs {first['quarter']} ({first['dollars_share']:.1%})"},
    {"label": "Bulk dollars, all quarters", "value": f"${total / 1e9:,.2f}B", "kind": "text"},
])

st.radio("Bundle size", list(BUNDLES), horizontal=True, key="bulk_bundle")
st.caption("The bundle size applies to every chart and number on this screen.")

# Question 10: bulk share of deals and dollars by quarter.
charts.headline(
    f"Bulk deals' share of dollars {moved(last['dollars_share'] - first['dollars_share'])} from "
    f"{first['dollars_share']:.1%} to {last['dollars_share']:.1%} since {first['quarter']}",
    f"{Scope} as a share of all market deals and of all dollar volume, by quarter, "
    f"{first['quarter']} to {last['quarter']}, all boroughs. A bulk deal is one sale covering two or "
    "more properties.",
    read="The dark line is the share of money that went into bulk deals; the gray line is their share of sales.",
)
charts.show(charts.line_chart(
    quarters, "quarter", [("dollars_share", "Share of dollars"), ("deals_share", "Share of deals")],
    kind="percent", zero=True,
))

# Question 11: bulk share of dollars, Jan-Sep of each year.
year_labels = years["year"].astype(str)
selected_totals = " · ".join(f"{y}: {s:.1%}" for y, s in zip(year_labels, years["dollars_share"]))
spike = (
    " The 2025 large-bundle figure is driven by three Manhattan deals totaling $686M (63% of that "
    "year's large-bundle dollars); without them it would be about 0.6%."
    if bundle != "small" else ""
)
if bundle == "all":
    small = loaders.bulk_share_jan_sep("small")
    large = loaders.bulk_share_jan_sep("large")
    lines = pd.DataFrame({
        "year": year_labels.to_numpy(),
        "small": small["dollars_share"].to_numpy(),
        "large": large["dollars_share"].to_numpy(),
    })
    series = [("small", "Small bundles"), ("large", "Large bundles")]
else:
    lines = pd.DataFrame({"year": year_labels.to_numpy(), "share": years["dollars_share"].to_numpy()})
    series = [("share", "Small bundles" if bundle == "small" else "Large bundles")]
charts.headline(
    f"Bulk share of dollars: {years['dollars_share'].iloc[-1]:.1%} in Jan–Sep {years['year'].iloc[-1]} "
    f"vs {years['dollars_share'].iloc[0]:.1%} in {years['year'].iloc[0]}",
    f"Share of all dollar volume that came from {bundle_words}, Jan–Sep of each year: "
    f"{selected_totals}.{spike}",
    read="Out of every $100 spent on property, how much went into bulk deals of each size.",
)
charts.show(charts.line_chart(lines, "year", series, kind="percent", zero=True, label_points=True))

# Question 12: bulk dollars by borough and by category.
top_borough = boroughs.sort_values("bulk_dollars", ascending=False).iloc[0]


def with_labels(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(label=[f"{charts.fmt(v, 'billions')} ({v / total:.0%})" for v in df["bulk_dollars"]])


charts.headline(
    f"{top_borough['borough_name']} accounts for {top_borough['bulk_dollars'] / total:.0%} of bulk dollars",
    f"Dollar volume of {bundle_words}, {first['quarter']} to {last['quarter']}, by borough and "
    "by property category, each with its share of the bulk total.",
    read="Longer bar, more bulk-deal money. The first chart is by borough, the second by property type.",
)
charts.show(charts.ranked_bar(
    with_labels(boroughs), "borough_name", "bulk_dollars", kind="money", text="label", top=len(boroughs),
    aligned=True,
))

mixed = categories[categories["category_name"] == "Mixed"]
named = categories[categories["category_name"] != "Mixed"].sort_values("bulk_dollars", ascending=False)
rows = [mixed, named.head(8)]
note = ""
if len(named) > 8:
    rows.append(pd.DataFrame({
        "category_name": ["All other categories"], "bulk_dollars": [named.iloc[8:]["bulk_dollars"].sum()],
    }))
    note = f" The {len(named) - 8} smallest categories are added together as \"All other categories\"."
category_rows = pd.concat(rows)
charts.show(charts.ranked_bar(
    with_labels(category_rows), "category_name", "bulk_dollars", kind="money", text="label",
    top=len(category_rows), pin_last="All other categories" if note else None,
    highlight="Mixed", aligned=True,
))
if len(mixed):
    st.caption(
        f"**Mixed** = one deal covering several property types: about "
        f"{float(mixed['bulk_dollars'].sum()) / total:.0%} of bulk dollars."
    )
    if note:
        with st.expander("What is in All other categories?"):
            st.caption(note.strip())

charts.committee_sentence()
