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
deals_change = last["deals"] / first["deals"] - 1
price_change = last["median_price"] / first["median_price"] - 1
latest_year = years.iloc[-1]

charts.takeaway(
    f"Deals are {moved(deals_change)} {abs(deals_change):.0%} and the median price is "
    f"{moved(price_change)} {abs(price_change):.0%} since Q1 2023; Jan–Sep dollar volume is "
    f"{moved(latest_year['volume_change'])} {abs(latest_year['volume_change']):.1%} on 2025."
)

borough_picker()
charts.stakes("Before choosing where to buy, we need to know if the whole market is growing or shrinking.")

charts.kpi_row([
    {"label": f"Deals, {last['quarter']}", "value": last["deals"], "kind": "count",
     "delta": deals_change, "delta_kind": "change", "versus": f"since {first['quarter']}"},
    {"label": f"Median price, {last['quarter']}", "value": last["median_price"], "kind": "money",
     "delta": price_change, "delta_kind": "change", "versus": f"since {first['quarter']}"},
    {"label": "Jan–Sep dollar volume", "value": latest_year["dollar_volume"], "kind": "billions",
     "delta": latest_year["volume_change"], "delta_kind": "change", "versus": "vs 2025"},
])

# Question 1: deals and median price by quarter, both indexed to 100.
charts.headline(
    f"Deals are {moved(deals_change)} {abs(deals_change):.0%} and prices "
    f"{moved(price_change)} {abs(price_change):.0%} since Q1 2023",
    f"Market deals and median sale price by quarter, {first['quarter']} to {last['quarter']}, "
    f"{where}. Each line is set to 100 at {first['quarter']}. "
    f"{first['quarter']}: {first['deals']:,.0f} deals, {charts.fmt(first['median_price'], 'money')} median. "
    f"{last['quarter']}: {last['deals']:,.0f} deals, {charts.fmt(last['median_price'], 'money')} median.",
    read="Both lines start at 100, so 118 means 18% higher than at the start of 2023. "
    "The dark line is the typical (middle) sale price.",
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

# Question 3: the same trend in each borough, one scale for all five.
by_borough = {name: indexed(loaders.quarterly_market(name)) for name in loaders.BOROUGHS}
low = min(min(d["deals_index"].min(), d["price_index"].min()) for d in by_borough.values())
high = max(max(d["deals_index"].max(), d["price_index"].max()) for d in by_borough.values())
price_moves = {b: d["median_price"].iloc[-1] / d["median_price"].iloc[0] - 1 for b, d in by_borough.items()}
deal_moves = {b: d["deals"].iloc[-1] / d["deals"].iloc[0] - 1 for b, d in by_borough.items()}
prices_up = sum(move > 0 for move in price_moves.values())
deals_up = sum(move > 0 for move in deal_moves.values())
best = max(price_moves, key=price_moves.get)
charts.headline(
    f"Median prices rose in {prices_up} of 5 boroughs and deals in {deals_up} of 5 since Q1 2023; "
    f"{best} prices rose most",
    "The same quarterly trend for each borough, Q1 2023 to Q3 2026, on one scale. "
    "Blue is median price, gray is deals; both start at 100. The borough dropdown does not change these charts.",
    read="One small chart per borough. The dark line is the typical price, the gray line the number of sales.",
)
for column, (name, data) in zip(st.columns(5), by_borough.items()):
    with column:
        st.markdown(f"**{name}**")
        st.markdown(f"Prices **{charts.fmt(price_moves[name], 'change')}**")
        small = charts.line_chart(
            data, "quarter", [("deals_index", "Deals"), ("price_index", "Median price")],
            kind="count", y_range=(low * 0.95, high * 1.05), height=220, compact=True,
        )
        small.data[0].line.color, small.data[0].line.width = charts.NEUTRAL, 2
        small.data[1].line.color = small.data[1].textfont.color = charts.ACCENT
        small.data[0].text = None
        small.update_xaxes(showticklabels=False)
        small.update_yaxes(showticklabels=False, showgrid=False)
        small.add_hline(y=100, line_color=charts.LIGHT, line_width=1)
        charts.show(small)
        end = data.iloc[-1]
        st.caption(f"{end['quarter']}: {end['deals']:,.0f} deals, {charts.fmt(end['median_price'], 'money')} median")

charts.committee_sentence()
