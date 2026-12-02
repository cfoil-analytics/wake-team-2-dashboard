"""Overview screen: one headline tile per brief question (Issue #22)."""

from conftest import open_screen, page_text, tile

from dashboard import metrics


def test_ac3_overview_median_tile(engine):
    j = metrics.jan_sep_market(engine).set_index("year")
    assert j.loc[2026, "median_price"] == 900000 and j.loc[2025, "median_price"] == 860000  # spec AC-3
    assert round(j.loc[2026, "median_change"] * 100, 2) == 4.65

    at = open_screen("overview")
    market = tile(at, "Market direction")
    assert market.value == "$900,000"
    assert market.delta == "+4.7% vs Jan–Sep 2025"
    text = page_text(at)
    assert "$860,000" in text  # the 2025 comparison
    assert f"${j.loc[2026, 'dollar_volume'] / 1e9:,.1f}B" in text  # dollar volume, same tile


def test_ac15_overview_momentum_tile(engine):
    counts = metrics.neighborhood_momentum(engine)["momentum_group"].value_counts()
    assert (counts["Gaining"], counts["Losing"]) == (51, 25)  # spec AC-15

    at = open_screen("overview")
    assert tile(at, "Neighborhood momentum").value == "51 Gaining"
    assert "25 Losing" in page_text(at)


def test_ac18_overview_top_premium_tile(engine):
    df = metrics.category_premiums(engine, 2026).sort_values("premium", ascending=False)
    assert df.iloc[0].category_name == "22 STORE BUILDINGS" and round(df.iloc[0].premium * 100, 2) == 192.22

    at = open_screen("overview")
    top = tile(at, "Top premium")
    assert (top.value, top.delta) == ("Store Buildings", "+192.2%")


def test_ac23_overview_bulk_share_tile(engine):
    j = metrics.bulk_share_jan_sep(engine, "all").set_index("year")
    assert (round(j.loc[2026, "dollars_share"] * 100, 1), round(j.loc[2023, "dollars_share"] * 100, 1)) == (8.8, 7.2)

    at = open_screen("overview")
    bulk = tile(at, "Bulk share of dollars")
    assert bulk.value == "8.8%"
    assert "7.2%" in (bulk.delta or "") + page_text(at)  # Jan-Sep 2023, the comparison
