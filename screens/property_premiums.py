"""Screen 4: Property premiums (questions 7-9)."""

import streamlit as st

from dashboard import charts, loaders

YEAR_CHOICES = [f"Jan–Sep {y}" for y in (2023, 2024, 2025, 2026)]
# The selector sits above the question 7 chart, lower than the tiles that use
# it, so its value is read from the session before the widget is drawn.
YEAR = int(st.session_state.get("premium_year", YEAR_CHOICES[-1])[-4:])

premiums = loaders.category_premiums(YEAR)
shift = loaders.premium_shift()
newer = loaders.new_construction_premium()

if premiums.empty:
    st.selectbox("Year", YEAR_CHOICES, index=len(YEAR_CHOICES) - 1, key="premium_year")
    charts.nothing_to_show(f"Jan–Sep {YEAR}")
    charts.committee_sentence()
    st.stop()
ranked = premiums.sort_values("premium", ascending=False)
best, worst = ranked.iloc[0], ranked.iloc[-1]
market_median = best["market_median"]


def possessive(name: str) -> str:
    return name + ("'" if name.endswith("s") else "'s")


def above_or_below(premium: float) -> str:
    return f"{abs(premium):.0%} {'above' if premium >= 0 else 'below'}"


charts.takeaway(
    f"{best['category_name']} command the biggest premium; "
    f"{worst['category_name']} sell at the deepest discount."
)

charts.stakes("This shows which kinds of property cost more or less than a typical sale. Costing more is not the same as earning more.")

charts.kpi_row([
    {"label": "Highest premium", "value": best["category_name"], "kind": "text",
     "delta": best["premium"], "delta_kind": "change", "note": f"Jan–Sep {YEAR}"},
    {"label": "Lowest premium", "value": worst["category_name"], "kind": "text",
     "delta": worst["premium"], "delta_kind": "change", "note": f"Jan–Sep {YEAR}"},
    {"label": "All-market median", "value": market_median, "kind": "money",
     "note": f"Jan–Sep {YEAR}"},
])

# Question 7: median price and premium by category.
charts.headline(
    f"{best['category_name']} sell for {above_or_below(best['premium'])} the market median",
    f"Median sale price of each major category in Jan–Sep {YEAR}, and its premium over the "
    f"all-market median of {charts.fmt(market_median, 'money')}. Single-property deals only. "
    "The category name shows its median price.",
    read="0% is the typical sale. +100% means that kind of property sells for twice as much. "
    "This compares whole sale prices, so bigger assets such as whole buildings rank high partly "
    "because of their size.",
)
st.selectbox("Year", YEAR_CHOICES, index=len(YEAR_CHOICES) - 1, key="premium_year")
by_price = ranked.assign(
    label=[f"{name} · {charts.fmt(price, 'millions')}"
           for name, price in zip(ranked["category_name"], ranked["category_median"])]
)
charts.show(charts.ranked_bar(
    by_price, "label", "premium", kind="change", top=len(by_price), negative_color=charts.LIGHT,
))

# Question 8: how each premium moved from 2023 to 2026.
rise = shift.sort_values("shift_points", ascending=False)
rose, fell = rise.iloc[0], rise.iloc[-1]
charts.headline(
    f"{possessive(rose['category_name'])} premium rose {rose['shift_points']:.1f} points; "
    f"{possessive(fell['category_name'])} fell {abs(fell['shift_points']):.1f}",
    "Each category's premium over the all-market median in Jan–Sep 2023 and Jan–Sep 2026. "
    "The vertical line is the market median. The year selector does not change this chart.",
    read="Gray dot is 2023, blue dot is 2026. The longer the line, the bigger the change.",
)
charts.show(charts.dumbbell(
    shift, "category_name", "premium_2023", "premium_2026", "Jan–Sep 2023", "Jan–Sep 2026"
))

# Question 9: do newer buildings sell for more?
newer_ranked = newer.sort_values("premium", ascending=False)
most, least = newer_ranked.iloc[0], newer_ranked.iloc[-1]
more_or_less = lambda premium: f"{abs(premium):.1%} {'more' if premium >= 0 else 'less'}"  # noqa: E731
charts.headline(
    f"Buyers pay {more_or_less(most['premium'])} for newer {most['category_name']}, "
    f"but {more_or_less(least['premium'])} for newer {least['category_name']}"
    if least["premium"] < 0 else
    f"Buyers pay {more_or_less(most['premium'])} for newer {most['category_name']}",
    "Median sale price of buildings built in 2015 or later against older buildings, single-property "
    "deals, Q1 2023 to Q3 2026. Elevator Co-ops are left out (fewer than 100 newer-building deals). "
    "The gap may partly reflect location, since newer buildings cluster in different neighborhoods "
    "(an assumption, not tested). Hover a bar for both medians.",
    read="Right of the middle: newer buildings sell for more than older ones. Left: for less.",
)
newer_ranked = newer_ranked.assign(
    hover=[f"{charts.fmt(p, 'change')}: newer {charts.fmt(n, 'money')}, older {charts.fmt(o, 'money')}"
           for p, n, o in zip(newer_ranked["premium"], newer_ranked["median_new"], newer_ranked["median_old"])]
)
charts.show(charts.ranked_bar(
    newer_ranked, "category_name", "premium", kind="change", top=len(newer_ranked),
    negative_color=charts.LIGHT, hover="hover",
))

charts.committee_sentence()
