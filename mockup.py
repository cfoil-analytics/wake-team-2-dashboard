"""The five screens as design.md draws them, with made-up numbers.

Run it with:  streamlit run mockup.py

This file never connects to the database. Every number is invented (a few
match the spec so the shapes are realistic). It exists so the team can sign
off on the layout before any real query is built; delete it when the live
dashboard is finished.
"""

import numpy as np
import pandas as pd
import streamlit as st

from dashboard import charts

SENTENCE = (
    "We counted each deal once at its sale price, using sales of $50,000 or more "
    "and leaving out stand-alone parking spaces and storage units."
)
BOROUGHS = ["Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"]
BOROUGH_SHARE = {"All boroughs": 1.0, "Manhattan": 0.30, "Brooklyn": 0.247, "Queens": 0.24, "Bronx": 0.10, "Staten Island": 0.08}
QUARTERS = [f"Q{q} {y}" for y in (2023, 2024, 2025, 2026) for q in (1, 2, 3, 4)][:15]
DEALS = [10280, 10950, 11420, 10100, 10560, 11300, 11680, 10420, 10900, 11610, 11980, 10750, 11250, 11820, 11997]
MEDIAN = [775000, 790000, 800000, 805000, 810000, 825000, 835000, 840000, 850000, 865000, 870000, 880000, 890000, 905000, 915000]
YEARS = [2023, 2024, 2025, 2026]
VOLUME = [55.55e9, 56.65e9, 65.25e9, 70.70e9]


def banner() -> None:
    st.warning("Mockup: made-up numbers")


def takeaway(text: str) -> None:
    st.header(text)


def committee() -> None:
    st.divider()
    st.caption(SENTENCE)


# ---------------------------------------------------------------- data

def quarter_frame(factor: float = 1.0, wobble: float = 0.0, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    noise = 1 + wobble * rng.standard_normal(15)
    deals = np.array(DEALS) * factor * noise
    median = np.array(MEDIAN) * (1 + (factor - 0.2) * 0.0) * (1 + wobble * rng.standard_normal(15) * 0.5)
    return pd.DataFrame({
        "Quarter": QUARTERS,
        "Deals": deals,
        "Median": median,
        "Deals index": deals / deals[0] * 100,
        "Median index": median / median[0] * 100,
    })


def neighborhoods() -> pd.DataFrame:
    rng = np.random.default_rng(11)
    prefixes = ["Bay", "Park", "Hill", "Kings", "Fort", "Mill", "Rose", "Glen", "River", "Oak",
                "Lake", "Elm", "Pine", "Harbor", "Grove", "Cedar", "Ridge", "Spring", "Union", "Court"]
    suffixes = ["Heights", "Village", "Gardens", "Terrace", "Park", "Beach", "Point", "Hill", "Green", "Slope"]
    names = [f"{p} {s}" for p in prefixes for s in suffixes]
    rng.shuffle(names)
    # 51 Gaining, 25 Losing, 115 Mixed (60 up on deals only, 55 up on price only)
    groups = ["Gaining"] * 51 + ["Losing"] * 25 + ["Mixed"] * 115
    xs, ys = [], []
    for index, group in enumerate(groups):
        a, b = rng.uniform(0.01, 0.38), rng.uniform(0.01, 0.42)
        if group == "Gaining":
            xs.append(a); ys.append(b)
        elif group == "Losing":
            xs.append(-a); ys.append(-b)
        elif index < 51 + 25 + 60:
            xs.append(a); ys.append(-b)
        else:
            xs.append(-a); ys.append(b)
    df = pd.DataFrame({"Neighborhood": names[:191], "Deal change": xs, "Price change": ys, "Group": groups})
    # the four extremes the spec names
    featured = {
        0: ("Arden Heights", 0.8182, 0.12, "Staten Island"),
        51: ("South Beach", -0.3816, -0.06, "Staten Island"),
        1: ("Holliswood", 0.05, 0.9705, "Queens"),
        52: ("Javits Center", -0.10, -0.4176, "Manhattan"),
    }
    # borough counts: Manhattan 40, Brooklyn 50, Queens 55, Bronx 18, Staten Island 28
    pool = ["Manhattan"] * 40 + ["Brooklyn"] * 50 + ["Queens"] * 55 + ["Bronx"] * 18 + ["Staten Island"] * 28
    for _, (_, _, _, borough) in featured.items():
        pool.remove(borough)
    rng.shuffle(pool)
    boroughs = iter(pool)
    df["Borough"] = [None] * 191
    for row in range(191):
        if row in featured:
            name, x, y, borough = featured[row]
            df.loc[row, ["Neighborhood", "Deal change", "Price change", "Borough"]] = [name, x, y, borough]
        else:
            df.loc[row, "Borough"] = next(boroughs)
    return df


CATEGORIES = pd.DataFrame(
    [  # category, premium Jan–Sep 2026, shift in points since 2023
        ("Store Buildings", 1.9222, 29.39),
        ("Office Buildings", 1.2100, 12.40),
        ("Elevator Condos", 0.8200, 6.10),
        ("Walkup Condos", 0.4100, 3.70),
        ("Three Family Homes", 0.1500, -2.20),
        ("Two Family Homes", 0.0600, 1.30),
        ("One Family Homes", -0.0400, -1.80),
        ("2–10 Unit Condos", -0.1800, -5.60),
        ("Elevator Rentals", -0.2600, -9.30),
        ("Elevator Co-ops", -0.3700, -4.10),
        ("Walkup Rentals", -0.4800, -28.19),
        ("Walkup Co-ops", -0.5583, -3.10),
    ],
    columns=["Category", "Premium 2026", "Shift"],
)
MARKET_MEDIAN_2026 = 900000


# ---------------------------------------------------------------- screens

def overview() -> None:
    banner()
    volume_change = VOLUME[3] / VOLUME[2] - 1
    takeaway(f"The market is still strengthening: Jan–Sep 2026 dollar volume is up {volume_change:.1%} on 2025.")
    charts.kpi_row([
        {"label": "Market direction (Jan–Sep 2026)", "value": VOLUME[3], "kind": "billions",
         "delta": volume_change, "delta_kind": "change", "versus": "vs 2025",
         "note": "Median price $900,000, +4.7% vs 2025"},
        {"label": "Neighborhoods gaining momentum", "value": 51, "kind": "count",
         "note": "25 are losing it"},
        {"label": "Top premium (Jan–Sep 2026)", "value": 1.9222, "kind": "change",
         "note": "Store Buildings"},
        {"label": "Bulk share of dollars (Jan–Sep 2026)", "value": 0.088, "kind": "percent",
         "delta": 1.6, "delta_kind": "points", "versus": "vs Jan–Sep 2023", "delta_color": "off"},
    ])
    st.caption("The four tiles lead to the Market pulse, Neighborhood momentum, Property premiums and Bulk deals screens.")
    committee()


def market_pulse() -> None:
    borough = st.sidebar.selectbox("Borough", ["All boroughs"] + BOROUGHS)
    share = BOROUGH_SHARE[borough]
    banner()
    data = quarter_frame(share, wobble=0.0)
    deals_up = data["Deals"].iloc[-1] / data["Deals"].iloc[0] - 1
    price_up = data["Median"].iloc[-1] / data["Median"].iloc[0] - 1
    takeaway(f"Deals and prices are both up since 2023: {deals_up:.0%} more deals and a {price_up:.0%} higher median.")
    charts.kpi_row([
        {"label": "Market deals, Q3 2026", "value": data["Deals"].iloc[-1], "kind": "count",
         "delta": deals_up, "delta_kind": "change", "versus": "since Q1 2023"},
        {"label": "Median sale price, Q3 2026", "value": data["Median"].iloc[-1], "kind": "money",
         "delta": price_up, "delta_kind": "change", "versus": "since Q1 2023"},
        {"label": "Dollar volume, Jan–Sep 2026", "value": VOLUME[3] * share, "kind": "billions",
         "delta": VOLUME[3] / VOLUME[2] - 1, "delta_kind": "change", "versus": "vs 2025"},
    ])

    charts.headline(
        f"Deals are up {deals_up:.0%} and prices {price_up:.0%} since Q1 2023",
        f"Market deals and median sale price by quarter, indexed to 100 at Q1 2023. {borough}.",
    )
    charts.show(charts.line_chart(
        data, "Quarter", [("Deals index", "Deals"), ("Median index", "Median price")], kind="count"))

    volumes = pd.DataFrame({"Year": [str(y) for y in YEARS], "Volume": [v * share for v in VOLUME]})
    changes = [None] + [VOLUME[i] / VOLUME[i - 1] - 1 for i in range(1, 4)]
    charts.headline(
        "Jan–Sep dollar volume grew every year, +8.4% in 2026",
        f"Dollar volume of market deals, January to September of each year. {borough}.",
    )
    point_text = [
        charts.fmt(v, "billions") + ("" if c is None else f" ({c:+.1%})")
        for v, c in zip(volumes["Volume"], changes)
    ]
    charts.show(charts.line_chart(
        volumes, "Year", [("Volume", "Volume")], kind="billions", label_points=True,
        height=300, labels=[point_text]))

    charts.headline(
        "The trend holds in every borough",
        "Deals, indexed to 100 at Q1 2023, in each borough. This section ignores the borough filter.",
    )
    all_idx = [quarter_frame(BOROUGH_SHARE[b], wobble=0.012, seed=i + 1) for i, b in enumerate(BOROUGHS)]
    low = min(frame["Deals index"].min() for frame in all_idx) - 3
    high = max(frame["Deals index"].max() for frame in all_idx) + 3
    for column, name, frame in zip(st.columns(5), BOROUGHS, all_idx):
        column.markdown(f"**{name}**")
        small = charts.line_chart(frame, "Quarter", [("Deals index", "")], kind="count", y_range=(low, high), height=220)
        small.update_layout(margin={"l": 0, "r": 40, "t": 5, "b": 0})
        small.update_xaxes(showticklabels=False)
        column.plotly_chart(small, width="stretch", config={"displayModeBar": False})
    committee()


def neighborhood_momentum() -> None:
    borough = st.sidebar.selectbox("Borough", ["All boroughs"] + BOROUGHS)
    banner()
    data = neighborhoods()
    if borough != "All boroughs":
        data = data[data["Borough"] == borough]
    if data.empty:
        takeaway("Neighborhood momentum")
        charts.nothing_to_show(borough)
        committee()
        return
    top_deal = data.loc[data["Deal change"].idxmax()]
    low_deal = data.loc[data["Deal change"].idxmin()]
    top_price = data.loc[data["Price change"].idxmax()]
    low_price = data.loc[data["Price change"].idxmin()]
    takeaway(
        f"{top_deal['Neighborhood']} leads on deals ({charts.fmt(top_deal['Deal change'], 'change')}); "
        f"{top_price['Neighborhood']} leads on price ({charts.fmt(top_price['Price change'], 'change')})."
    )
    charts.kpi_row([
        {"label": "Largest rise in deals", "value": top_deal["Deal change"], "kind": "change", "note": top_deal["Neighborhood"]},
        {"label": "Largest fall in deals", "value": low_deal["Deal change"], "kind": "change", "note": low_deal["Neighborhood"]},
        {"label": "Largest rise in median price", "value": top_price["Price change"], "kind": "change", "note": top_price["Neighborhood"]},
        {"label": "Largest fall in median price", "value": low_price["Price change"], "kind": "change", "note": low_price["Neighborhood"]},
    ])
    count = len(data)
    caption = f"Latest 12 months vs the 12 before. {count} neighborhoods with at least 50 market deals in each period. {borough}."

    charts.headline(f"{top_deal['Neighborhood']} gained the most deals, {low_deal['Neighborhood']} lost the most", caption)
    charts.show(charts.diverging_bar(data, "Neighborhood", "Deal change"))

    charts.headline(
        f"{top_price['Neighborhood']}'s median price rose the most, {low_price['Neighborhood']}'s fell the most",
        caption + " Single-property deals only.",
    )
    charts.show(charts.diverging_bar(data, "Neighborhood", "Price change"))

    counts = data["Group"].value_counts()
    gaining, losing, mixed = (int(counts.get(g, 0)) for g in ("Gaining", "Losing", "Mixed"))
    charts.headline(
        f"{gaining} neighborhoods show clear momentum, {losing} are losing it",
        "Gaining: more deals and a higher median price. Losing: fewer deals and a lower median price. Mixed: the rest.",
    )
    charts.kpi_row([
        {"label": "Gaining", "value": gaining, "kind": "count", "note": f"{gaining / count:.1%} of {count}"},
        {"label": "Losing", "value": losing, "kind": "count", "note": f"{losing / count:.1%} of {count}"},
        {"label": "Mixed", "value": mixed, "kind": "count", "note": f"{mixed / count:.1%} of {count}"},
    ])
    charts.show(charts.quadrant_scatter(data, "Deal change", "Price change", "Group", "Neighborhood"))
    with st.expander(f"See all {count} neighborhoods"):
        chosen = st.multiselect("Show groups", ["Gaining", "Losing", "Mixed"], default=["Gaining", "Losing", "Mixed"])
        order = {"Gaining": 0, "Losing": 1, "Mixed": 2}
        table = data[data["Group"].isin(chosen)].assign(_o=lambda d: d["Group"].map(order))
        table = table.sort_values(["_o", "Deal change"], ascending=[True, False]).drop(columns="_o")
        st.dataframe(
            table[["Neighborhood", "Borough", "Deal change", "Price change", "Group"]],
            hide_index=True, width="stretch",
            column_config={
                "Deal change": st.column_config.NumberColumn(format="percent"),
                "Price change": st.column_config.NumberColumn(format="percent"),
            },
        )
    committee()


def property_premiums() -> None:
    banner()
    takeaway("Store Buildings command the biggest premium (+192.2%); co-ops sell at the deepest discount.")
    charts.kpi_row([
        {"label": "Highest premium", "value": 1.9222, "kind": "change", "note": "Store Buildings"},
        {"label": "Lowest premium", "value": -0.5583, "kind": "change", "note": "Walkup Co-ops"},
        {"label": "All-market median price", "value": MARKET_MEDIAN_2026, "kind": "money", "note": "Jan–Sep 2026"},
    ])

    charts.headline(
        "Store Buildings sell for 192% above the market median",
        "Median sale price of single-property deals in each major category, against the all-market median. Jan–Sep of the year chosen.",
    )
    year = st.selectbox("Year", [2026, 2025, 2024, 2023], format_func=lambda y: f"Jan–Sep {y}", key="premium_year")
    data = CATEGORIES.assign(Premium=lambda d: d["Premium 2026"] - d["Shift"] / 100 * (2026 - year) / 3)
    data["Label"] = [
        f"{name} · {charts.fmt(MARKET_MEDIAN_2026 * (1 + p), 'millions' if MARKET_MEDIAN_2026 * (1 + p) >= 1e6 else 'money')}"
        for name, p in zip(data["Category"], data["Premium"])
    ]
    charts.show(charts.ranked_bar(data, "Label", "Premium", kind="change", top=12, negative_color=charts.MUTED))

    best, worst = CATEGORIES.loc[CATEGORIES["Shift"].idxmax()], CATEGORIES.loc[CATEGORIES["Shift"].idxmin()]
    charts.headline(
        f"{best['Category']}' premium rose {best['Shift']:.1f} points; {worst['Category']}' fell {abs(worst['Shift']):.1f}",
        "Premium in Jan–Sep 2023 and Jan–Sep 2026 against the all-market median (the vertical line at 0). "
        "This section ignores the year selector.",
    )
    shift = CATEGORIES.assign(Start=lambda d: d["Premium 2026"] - d["Shift"] / 100, End=lambda d: d["Premium 2026"])
    charts.show(charts.dumbbell(shift, "Category", "Start", "End", "Jan–Sep 2023", "Jan–Sep 2026"))

    newer = pd.DataFrame(
        [("Walkup Condos", 0.5084, 1_150_000, 762_000), ("Elevator Condos", 0.1963, 1_480_000, 1_237_000),
         ("Store Buildings", 0.1100, 3_200_000, 2_880_000), ("Office Buildings", 0.0700, 3_900_000, 3_650_000),
         ("Two Family Homes", 0.0400, 1_150_000, 1_106_000), ("One Family Homes", 0.0300, 1_040_000, 1_010_000),
         ("Walkup Rentals", -0.0600, 1_800_000, 1_915_000), ("2–10 Unit Condos", -0.1943, 690_000, 856_000)],
        columns=["Category", "Gap", "Newer", "Older"],
    )
    newer["Hover"] = [f"Newer {charts.fmt(n, 'money')} vs older {charts.fmt(o, 'money')}" for n, o in zip(newer["Newer"], newer["Older"])]
    charts.headline(
        "Buyers pay 50.8% more for newer Walkup Condos, but 19.4% less for newer 2–10 Unit Condos",
        "Median price of buildings built 2015 or later against older ones, single-property deals, Q1 2023–Q3 2026. "
        "Elevator Co-ops is left out (fewer than 100 newer-building deals). The gap may partly reflect location, "
        "since newer buildings cluster in different neighborhoods. This section ignores the year selector.",
    )
    charts.show(charts.ranked_bar(newer, "Category", "Gap", kind="change", top=8, negative_color=charts.MUTED, hover="Hover"))
    committee()


def bulk_deals() -> None:
    banner()
    takeaway("Bulk deals are a small share of deals (2.2%) but a larger share of dollars (6.9%).")
    charts.kpi_row([
        {"label": "Bulk share of deals, Q3 2026", "value": 0.0222, "kind": "percent",
         "delta": -0.26, "delta_kind": "points", "versus": "vs Q1 2023", "delta_color": "off"},
        {"label": "Bulk share of dollars, Q3 2026", "value": 0.0692, "kind": "percent",
         "delta": -2.13, "delta_kind": "points", "versus": "vs Q1 2023", "delta_color": "off"},
        {"label": "Bulk dollars, Q1 2023–Q3 2026", "value": 28.15e9, "kind": "billions"},
    ])
    size = st.radio(
        "Bundle size (applies to every chart on this screen)",
        ["All bulk deals", "Small bundles (2–5)", "Large bundles (6+)"], horizontal=True,
    )
    scale = {"All bulk deals": 1.0, "Small bundles (2–5)": 0.72, "Large bundles (6+)": 0.28}[size]

    steps = np.linspace(0, 1, 15)
    wiggle = np.sin(np.arange(15) * 1.7) * np.sin(np.pi * steps) * 0.0015  # zero at both ends
    quarterly = pd.DataFrame({
        "Quarter": QUARTERS,
        "Deals": (0.0248 + (0.0222 - 0.0248) * steps + wiggle * 0.4) * scale,
        "Dollars": (0.0905 + (0.0692 - 0.0905) * steps + wiggle * 4) * scale,
    })
    charts.headline(
        "Bulk deals' share of dollars fell from 9.1% to 6.9% since Q1 2023",
        f"Share of market deals and of dollar volume that came from bulk deals, by quarter. {size}.",
    )
    charts.show(charts.line_chart(quarterly, "Quarter", [("Dollars", "Dollars"), ("Deals", "Deals")], kind="percent", zero=True))

    total, large = [0.072, 0.080, 0.100, 0.088], [0.006, 0.005, 0.017, 0.003]
    yearly = pd.DataFrame({
        "Year": [str(y) for y in YEARS], "Total": total, "Large": large,
        "Small": [t - l for t, l in zip(total, large)],
    })
    charts.headline(
        "Bulk share of dollars: 8.8% in Jan–Sep 2026 against 7.2% in 2023",
        "Bulk-deal share of dollar volume, Jan–Sep of each year. "
        "The 2025 large-bundle figure is driven by three Manhattan deals totaling $686M (63% of that year's "
        "large-bundle dollars); without them it would be about 0.6%.",
    )
    if size == "All bulk deals":
        lines = [("Small", "Small bundles"), ("Large", "Large bundles")]
    elif size.startswith("Small"):
        lines = [("Small", "Small bundles")]
    else:
        lines = [("Large", "Large bundles")]
    charts.show(charts.line_chart(yearly, "Year", lines, kind="percent", zero=True, label_points=True, height=300))

    boroughs = pd.DataFrame({"Borough": BOROUGHS, "Dollars": np.array([16.13, 5.6, 3.4, 1.9, 1.12]) * 1e9 * scale})
    cats = pd.DataFrame({
        "Category": ["Store Buildings", "Elevator Condos", "Office Buildings", "Elevator Rentals", "Walkup Rentals",
                     "Two Family Homes", "Three Family Homes", "Walkup Condos", "One Family Homes",
                     "Elevator Co-ops", "2–10 Unit Condos", "Walkup Co-ops", "Mixed"],
        "Dollars": np.array([3.1, 2.6, 2.0, 1.7, 1.4, 1.0, 0.8, 0.7, 0.5, 0.4, 0.25, 0.14, 13.56]) * 1e9 * scale,
    })
    grand = boroughs["Dollars"].sum()
    for frame in (boroughs, cats):
        frame["Text"] = [f"{charts.fmt(v, 'billions')} ({v / grand:.0%})" for v in frame["Dollars"]]
    mixed_share = cats.loc[cats["Category"] == "Mixed", "Dollars"].iloc[0] / grand
    charts.headline(
        f"Manhattan accounts for {boroughs['Dollars'].iloc[0] / grand:.0%} of bulk dollars",
        f"Dollar volume of bulk deals by borough, Q1 2023–Q3 2026. {size}.",
    )
    charts.show(charts.ranked_bar(boroughs, "Borough", "Dollars", kind="money", top=5, text="Text"))
    charts.headline(
        "Mixed-category deals are the largest single block",
        f"Dollar volume of bulk deals by category, Q1 2023–Q3 2026. {size}. "
        f"\"Mixed\" is deals whose properties span more than one category: about {mixed_share:.0%} of bulk dollars.",
    )
    charts.show(charts.ranked_bar(cats, "Category", "Dollars", kind="money", top=12, text="Text", pin_last="Mixed"))
    committee()


if __name__ == "__main__":
    st.set_page_config(page_title="Mockup", layout="wide")
    pages = [
        st.Page(overview, title="Overview", url_path="overview", default=True),
        st.Page(market_pulse, title="Market pulse", url_path="market-pulse"),
        st.Page(neighborhood_momentum, title="Neighborhood momentum", url_path="neighborhood-momentum"),
        st.Page(property_premiums, title="Property premiums", url_path="property-premiums"),
        st.Page(bulk_deals, title="Bulk deals", url_path="bulk-deals"),
    ]
    st.navigation(pages).run()
