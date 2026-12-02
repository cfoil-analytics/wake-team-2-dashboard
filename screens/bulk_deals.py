"""Screen 5: Bulk deals (questions 10-12)."""

import pandas as pd
import streamlit as st

from dashboard import charts, loaders

BUNDLE = "all"  # the bundle-size toggle (a later task) sets this for every chart

quarters = loaders.bulk_share_by_quarter(BUNDLE)
first, last = quarters.iloc[0], quarters.iloc[-1]
years = loaders.bulk_share_jan_sep(BUNDLE)
boroughs = loaders.bulk_dollars_by_borough(BUNDLE)
categories = loaders.bulk_dollars_by_category(BUNDLE)
total = float(boroughs["bulk_dollars"].sum())


def moved(change: float) -> str:
    return "rose" if change >= 0 else "fell"


charts.takeaway(
    f"Bulk deals are a small share of deals ({last['deals_share']:.1%}) but a larger share of "
    f"dollars ({last['dollars_share']:.1%}) in {last['quarter']}."
)

charts.kpi_row([
    {"label": f"Bulk share of deals, {last['quarter']}", "value": last["deals_share"], "kind": "percent",
     "delta": (last["deals_share"] - first["deals_share"]) * 100, "delta_kind": "points",
     "versus": f"vs {first['quarter']} ({first['deals_share']:.1%})"},
    {"label": f"Bulk share of dollars, {last['quarter']}", "value": last["dollars_share"], "kind": "percent",
     "delta": (last["dollars_share"] - first["dollars_share"]) * 100, "delta_kind": "points",
     "versus": f"vs {first['quarter']} ({first['dollars_share']:.1%})"},
    {"label": "Bulk dollars, all quarters", "value": f"${total / 1e9:,.2f}B", "kind": "text"},
])

# Question 10: bulk share of deals and dollars by quarter.
charts.headline(
    f"Bulk deals' share of dollars {moved(last['dollars_share'] - first['dollars_share'])} from "
    f"{first['dollars_share']:.1%} to {last['dollars_share']:.1%} since {first['quarter']}",
    "Bulk deals (one sale covering two or more properties) as a share of all market deals and of all "
    f"dollar volume, by quarter, {first['quarter']} to {last['quarter']}, all boroughs.",
)
charts.show(charts.line_chart(
    quarters, "quarter", [("dollars_share", "Share of dollars"), ("deals_share", "Share of deals")],
    kind="percent", zero=True,
))

# Question 11: bulk share of dollars, Jan-Sep of each year.
small = loaders.bulk_share_jan_sep("small")
large = loaders.bulk_share_jan_sep("large")
by_year = years.assign(year=years["year"].astype(str))
all_bulk = " · ".join(
    f"{year}: {share:.1%}" for year, share in zip(by_year["year"], by_year["dollars_share"])
)
charts.headline(
    f"Bulk share of dollars: {years['dollars_share'].iloc[-1]:.1%} in Jan–Sep {years['year'].iloc[-1]} "
    f"vs {years['dollars_share'].iloc[0]:.1%} in {years['year'].iloc[0]}",
    f"All bulk deals, share of dollar volume, Jan–Sep of each year: {all_bulk}. "
    "The 2025 large-bundle figure is driven by three Manhattan deals totaling $686M (63% of that "
    "year's large-bundle dollars); without them it would be about 0.6%.",
)
charts.show(charts.line_chart(
    pd.DataFrame({
        "year": small["year"].astype(str),
        "small": small["dollars_share"].to_numpy(),
        "large": large["dollars_share"].to_numpy(),
    }),
    "year", [("small", "Small bundles"), ("large", "Large bundles")],
    kind="percent", zero=True, label_points=True,
))

# Question 12: bulk dollars by borough and by category.
top_borough = boroughs.sort_values("bulk_dollars", ascending=False).iloc[0]


def with_labels(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(label=[
        f"{charts.fmt(v, 'billions')} ({v / total:.0%})" for v in df["bulk_dollars"]
    ])


charts.headline(
    f"{top_borough['borough_name']} accounts for {top_borough['bulk_dollars'] / total:.0%} of bulk dollars",
    f"Dollar volume of bulk deals, {first['quarter']} to {last['quarter']}, by borough and by property "
    "category, each with its share of the bulk total.",
)
charts.show(charts.ranked_bar(
    with_labels(boroughs), "borough_name", "bulk_dollars", kind="money", text="label", top=len(boroughs),
))

mixed = categories[categories["category_name"] == "Mixed"]
named = categories[categories["category_name"] != "Mixed"].sort_values("bulk_dollars", ascending=False)
shown_named = named.head(8)
rest = named.iloc[8:]["bulk_dollars"].sum()
category_rows = pd.concat([
    shown_named,
    pd.DataFrame({"category_name": ["All other categories"], "bulk_dollars": [rest]}),
    mixed,
])
mixed_share = float(mixed["bulk_dollars"].sum()) / total
category_note = (
    f"\"Mixed\" (a bulk deal that spans several property categories) is about {mixed_share:.0%} of bulk "
    f"dollars. The {len(named) - 8} smallest categories are added together as \"All other categories\"."
)
charts.show(charts.ranked_bar(
    with_labels(category_rows), "category_name", "bulk_dollars", kind="money", text="label",
    top=len(category_rows), pin_last="Mixed",
))
st.caption(category_note)

charts.committee_sentence()
