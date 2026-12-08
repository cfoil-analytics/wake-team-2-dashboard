"""Screen 2: Market pulse (questions 1-3)."""

import pandas as pd
import streamlit as st

from dashboard import charts, loaders


def moved(change: float) -> str:
    return "up" if change >= 0 else "down"


def indexed(df: pd.DataFrame) -> pd.DataFrame:
    """Deals and median price, each set to 100 at the first quarter."""
    return df.assign(
        deals_index=df["deals"] / df["deals"].iloc[0] * 100,
        price_index=df["median_price"] / df["median_price"].iloc[0] * 100,
    )


# The dropdown is drawn under the headline, so its value is read first.
borough = st.session_state.get("market_borough", loaders.ALL_BOROUGHS)


def borough_picker() -> None:
    st.selectbox("Borough", [loaders.ALL_BOROUGHS] + loaders.BOROUGHS, key="market_borough")

where = borough.lower() if borough == loaders.ALL_BOROUGHS else borough

raw_quarters = loaders.quarterly_market(borough)
years = loaders.jan_sep_market(borough)
if raw_quarters.empty or years.empty:
    borough_picker()
    charts.nothing_to_show(where)
    charts.committee_sentence()
    st.stop()
quarters = indexed(raw_quarters)
first, last = quarters.iloc[0], quarters.iloc[-1]
# Growth is always Jan-Sep against Jan-Sep, so the seasons cannot distort it.
base_year, prior_year, latest_year = years.iloc[0], years.iloc[-2], years.iloc[-1]
deals_on_prior = latest_year["deals"] / prior_year["deals"] - 1
deals_on_base = latest_year["deals"] / base_year["deals"] - 1
price_on_prior = latest_year["median_change"]
price_on_base = latest_year["median_price"] / base_year["median_price"] - 1

charts.takeaway(
    f"Jan–Sep 2026: the median price is {moved(price_on_prior)} {abs(price_on_prior):.1%} on 2025, "
    f"but the number of deals is {moved(deals_on_prior)} {abs(deals_on_prior):.1%}."
)

borough_picker()
charts.stakes("Before choosing where to buy, we need to know if the whole market is growing or shrinking.")

charts.kpi_row([
    {"label": "Jan–Sep 2026 deals", "value": latest_year["deals"], "kind": "count",
     "delta": deals_on_prior, "delta_kind": "change", "versus": "vs 2025"},
    {"label": "Jan–Sep 2026 median price", "value": latest_year["median_price"], "kind": "money",
     "delta": price_on_prior, "delta_kind": "change", "versus": "vs 2025"},
    {"label": "Jan–Sep dollar volume", "value": latest_year["dollar_volume"], "kind": "billions",
     "delta": latest_year["volume_change"], "delta_kind": "change", "versus": "vs 2025"},
])

# Question 1: deals and median price by quarter, both indexed to 100.
charts.headline(
    f"Jan–Sep deals are {moved(deals_on_base)} {abs(deals_on_base):.1%} on 2023 and "
    f"{moved(deals_on_prior)} {abs(deals_on_prior):.1%} on 2025; prices are "
    f"{moved(price_on_base)} {abs(price_on_base):.1%} on 2023",
    f"Market deals and median sale price by quarter, {first['quarter']} to {last['quarter']}, "
    f"{where}. Each line is set to 100 at {first['quarter']}. "
    f"{first['quarter']}: {first['deals']:,.0f} deals, {charts.fmt(first['median_price'], 'money')} median. "
    f"{last['quarter']}: {last['deals']:,.0f} deals, {charts.fmt(last['median_price'], 'money')} median.",
    read="Both lines start at 100, so 118 means 18% higher than at the start of 2023. "
    "The dark line is the typical (middle) sale price. Deals rise and fall with the season, "
    "so compare the same quarter of different years.",
)
trend = charts.line_chart(
    quarters, "quarter", [("deals_index", "Deals"), ("price_index", "Median price")], kind="count",
)
trend.data[0].line.color = trend.data[0].textfont.color = charts.DARK_NEUTRAL
trend.data[1].line.color = trend.data[1].textfont.color = charts.ACCENT
trend.data[1].line.width = 5
charts.show(trend)

# Question 2: Jan-Sep dollar volume by year.
labels = [charts.fmt(years["dollar_volume"].iloc[0], "billions")] + [
    f"{charts.fmt(v, 'billions')} ({charts.fmt(c, 'change')})"
    for v, c in zip(years["dollar_volume"].iloc[1:], years["volume_change"].iloc[1:])
]
grew_every_year = bool((years["volume_change"].iloc[1:] > 0).all())
charts.headline(
    (f"Jan–Sep dollar volume grew every year, {charts.fmt(latest_year['volume_change'], 'change')} in 2026"
     if grew_every_year else
     f"Jan–Sep dollar volume is {moved(latest_year['volume_change'])} "
     f"{abs(latest_year['volume_change']):.1%} in 2026 on 2025"),
    f"Dollar volume of market deals from January to September of each year, {where}. "
    "Each label shows the change on the year before.",
    read="Each bar is all the money spent on property from January to September. Taller means a busier market.",
)
charts.show(charts.year_columns(
    years.assign(year=years["year"].astype(str)), "year", "dollar_volume", "Dollar volume", labels,
))

# Question 3: price growth in each borough, one bar each.
by_borough = {name: loaders.quarterly_market(name) for name in loaders.BOROUGHS}
by_year = {name: loaders.jan_sep_market(name) for name in loaders.BOROUGHS}
price_moves = {b: d["median_price"].iloc[-1] / d["median_price"].iloc[0] - 1 for b, d in by_year.items()}
deal_moves = {b: d["deals"].iloc[-1] / d["deals"].iloc[0] - 1 for b, d in by_year.items()}
prices_up = sum(move > 0 for move in price_moves.values())
deals_up = sum(move > 0 for move in deal_moves.values())
best = max(price_moves, key=price_moves.get)
latest = "; ".join(
    f"{name} {d['deals'].iloc[-1]:,.0f} deals, {charts.fmt(d['median_price'].iloc[-1], 'money')} median"
    for name, d in by_borough.items()
)
charts.headline(
    f"Median prices rose in {prices_up} of 5 boroughs and deals in {deals_up} of 5, Jan–Sep 2026 vs 2023; "
    f"{best} prices rose most",
    "Change in median sale price, Jan–Sep 2023 to Jan–Sep 2026. The borough dropdown does not change this chart. "
    f"Q3 2026: {latest}.",
    footnote=charts.COMMITTEE_SENTENCE,
)
growth = pd.DataFrame({"borough": list(price_moves), "move": list(price_moves.values())})
growth["label"] = [charts.fmt(move, "change") for move in growth["move"]]
charts.show(charts.ranked_bar(
    growth, "borough", "move", kind="percent", text="label", top=len(growth), aligned=True,
))
