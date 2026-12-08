"""Screen 3: Neighborhood momentum (questions 4-6)."""

import pandas as pd
import streamlit as st

from dashboard import charts, loaders

# The dropdown is drawn under the headline, so its value is read first.
borough = st.session_state.get("momentum_borough", loaders.ALL_BOROUGHS)


def borough_picker() -> None:
    st.selectbox("Borough", [loaders.ALL_BOROUGHS] + loaders.BOROUGHS, key="momentum_borough")

momentum = loaders.neighborhood_momentum(borough)

if momentum.empty:
    borough_picker()
    charts.nothing_to_show("this borough")
    charts.committee_sentence()
    st.stop()

total = len(momentum)
by_deals = momentum.sort_values("deal_change", ascending=False)
by_price = momentum.sort_values("price_change", ascending=False)
deal_up, deal_down = by_deals.iloc[0], by_deals.iloc[-1]
price_up, price_down = by_price.iloc[0], by_price.iloc[-1]

deal_note = " (price fell, so it is Mixed)" if deal_up["price_change"] < 0 else ""
charts.takeaway(
    f"{deal_up['neighborhood_name']} leads on deals{deal_note}; "
    f"{price_up['neighborhood_name']} leads on price, on {price_up['deals_latest']:,.0f} sales."
)


borough_picker()
charts.stakes("These are the neighborhoods to put money into, and the ones to avoid.")

# Question 6: Gaining, Losing and Mixed neighborhoods.
counts = momentum["momentum_group"].value_counts()
gaining, losing = int(counts.get("Gaining", 0)), int(counts.get("Losing", 0))
charts.headline(
    f"{gaining} neighborhoods show clear momentum, {losing} are losing it",
    "Gaining: deals and median price both up. Losing: both down. Mixed: one up and one down. "
    "Hover a dot for its neighborhood.",
    read="Each dot is a neighborhood. Top right (blue) is heating up; bottom left (red) is cooling down.",
)
with st.container(key="momentum_groups"):
    charts.kpi_row([
        {"label": group, "value": int(counts.get(group, 0)), "kind": "count",
         "note": f"neighborhoods  \n{counts.get(group, 0) / total:.1%} of the {total} "
                 "with enough sales to compare"}
        for group in ("Gaining", "Losing", "Mixed")
    ])
charts.show(charts.quadrant_scatter(
    momentum, "deal_change", "price_change", "momentum_group", "neighborhood_name",
    also=deal_up["neighborhood_name"],
))

def change_tile(label: str, row: pd.Series, column: str) -> dict:
    return {"label": label, "value": row["neighborhood_name"], "kind": "text",
            "delta": row[column], "delta_kind": "change"}


charts.kpi_row([
    change_tile("Largest deal rise", deal_up, "deal_change"),
    change_tile("Largest deal fall", deal_down, "deal_change"),
    change_tile("Largest price rise", price_up, "price_change"),
    change_tile("Largest price fall", price_down, "price_change"),
])

period = "the latest 12 months (Oct 2025 to Sep 2026) against the 12 months before"
where = "" if borough == loaders.ALL_BOROUGHS else f" in {borough}"
eligible = f"{total} eligible neighborhoods{where} (at least 50 market deals in each period)"
if total < 20:
    eligible += f". Fewer than 20 qualify, so all {total} are shown, ranked"

# Question 4: change in the number of deals.
charts.headline(
    f"{deal_up['neighborhood_name']} gained the most deals, {deal_down['neighborhood_name']} lost the most",
    f"Change in market deals, {period}. {eligible}.",
    read="Longer bar, bigger change in the number of sales. Right is more sales, left is fewer.",
)
charts.show(charts.diverging_bar(momentum, "neighborhood_name", "deal_change"))

# Question 5: change in the median price.
charts.headline(
    f"{price_up['neighborhood_name']}'s median price rose the most, "
    f"{price_down['neighborhood_name']}'s fell the most",
    f"Change in median sale price, {period}. Single-property deals only, the same {total} neighborhoods.",
    read="Same idea, for the typical (middle) sale price. Right got pricier, left got cheaper.",
)
charts.show(charts.diverging_bar(momentum, "neighborhood_name", "price_change"))

with st.expander(f"See all {total} neighborhoods"):
    group = st.radio("Show", ["All", "Gaining", "Losing", "Mixed"], horizontal=True)
    order = {"Gaining": 0, "Losing": 1, "Mixed": 2}
    table = momentum.assign(_order=momentum["momentum_group"].map(order))
    if group != "All":
        table = table[table["momentum_group"] == group]
    table = table.sort_values(["_order", "deal_change"], ascending=[True, False])
    st.dataframe(
        pd.DataFrame({
            "Neighborhood": table["neighborhood_name"],
            "Borough": table["borough_name"],
            "Deal change": table["deal_change"] * 100,
            "Price change": table["price_change"] * 100,
            "Group": table["momentum_group"],
            "Sales, latest 12 months": table["deals_latest"],
            "Sales, 12 months before": table["deals_prior"],
        }),
        hide_index=True,
        width="stretch",
        column_config={
            "Deal change": st.column_config.NumberColumn(format="%+.1f%%"),
            "Price change": st.column_config.NumberColumn(format="%+.1f%%"),
        },
    )

charts.committee_sentence()
