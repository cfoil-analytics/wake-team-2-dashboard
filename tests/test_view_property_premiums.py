"""Property premiums screen, questions 7 to 9 (Issue #20), default year Jan-Sep 2026."""

from conftest import figures, numbers, open_screen, page_text, tile

from dashboard import metrics


def test_ac16_premiums_view_12_categories_top_and_bottom(engine):
    df = metrics.category_premiums(engine, 2026).sort_values("premium", ascending=False)
    assert len(df) == 12  # spec AC-16
    assert df.iloc[0].category_name == "22 STORE BUILDINGS"
    assert round(df.iloc[0].premium * 100, 2) == 192.22
    assert df.iloc[-1].category_name == "09 COOPS - WALKUP APARTMENTS"
    assert round(df.iloc[-1].premium * 100, 2) == -55.83

    at = open_screen("property_premiums")
    fig = figures(at)[0]
    names, values = list(fig.data[0].y), numbers(fig.data[0].x)
    assert len(names) == 12
    assert names[0].startswith("Store Buildings") and names[-1].startswith("Walkup Co-ops")
    assert abs(values[0] - df.iloc[0].premium) < 1e-9
    assert abs(values[-1] - df.iloc[-1].premium) < 1e-9
    top, bottom = tile(at, "Highest premium"), tile(at, "Lowest premium")
    assert (top.value, top.delta) == ("Store Buildings", "+192.2%")
    assert (bottom.value, bottom.delta) == ("Walkup Co-ops", "-55.8%")
    assert tile(at, "All-market median").value == f"${int(df.iloc[0].market_median):,}"


def test_ac19_premiums_view_shift_extremes(engine):
    df = metrics.premium_shift(engine).sort_values("shift_points", ascending=False)
    assert df.iloc[0].category_name == "22 STORE BUILDINGS"
    assert round(df.iloc[0].shift_points, 2) == 29.39  # spec AC-19
    assert df.iloc[-1].category_name == "07 RENTALS - WALKUP APARTMENTS"
    assert round(df.iloc[-1].shift_points, 2) == -28.19

    at = open_screen("property_premiums")
    fig = figures(at)[1]
    rows = {t.name: t for t in fig.data}
    labels = list(fig.data[-1].text)  # the "+29.4 pts" column, smallest change first
    names = list(fig.data[-1].y)
    assert (names[-1], labels[-1]) == ("Store Buildings", "+29.4 pts")
    assert (names[0], labels[0]) == ("Walkup Rentals", "-28.2 pts")
    assert len(names) == 12 and "Jan–Sep 2023" in rows and "Jan–Sep 2026" in rows
    assert "29.4 points" in page_text(at) and "28.2" in page_text(at)


def test_ac20_premiums_view_8_new_construction_categories(engine):
    df = metrics.new_construction_premium(engine).sort_values("premium", ascending=False)
    assert len(df) == 8  # spec AC-20
    by_name = dict(zip(df.category_name, df.premium))
    assert round(by_name["13 CONDOS - ELEVATOR APARTMENTS"] * 100, 2) == 19.63
    assert round(by_name["12 CONDOS - WALKUP APARTMENTS"] * 100, 2) == 50.84
    assert round(by_name["15 CONDOS - 2-10 UNIT RESIDENTIAL"] * 100, 2) == -19.43
    assert "10 COOPS - ELEVATOR APARTMENTS" not in by_name

    at = open_screen("property_premiums")
    fig = figures(at)[2]
    names, values = list(fig.data[0].y), numbers(fig.data[0].x)
    assert len(names) == 8 and "Elevator Co-ops" not in names
    assert (names[0], names[-1]) == ("Walkup Condos", "2–10 Unit Condos")
    shown = dict(zip(names, values))
    assert abs(shown["Elevator Condos"] - by_name["13 CONDOS - ELEVATOR APARTMENTS"]) < 1e-9
    assert "Elevator Co-ops" in page_text(at)  # the caption says why it is left out
    hover = fig.data[0].customdata[0][0]
    assert "$" in hover and "newer" in hover.lower() and "older" in hover.lower()
