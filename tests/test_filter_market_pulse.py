"""Borough dropdown on Market pulse (Issue #23)."""

from conftest import choose, figure_with, figures, numbers, open_screen, page_text, tile

from dashboard import metrics


def test_ac5_brooklyn_selection_shows_17_48b(engine):
    j = metrics.jan_sep_market(engine, "Brooklyn")
    assert round(j["dollar_volume"].iloc[-1] / 1e9, 2) == 17.48  # spec AC-5

    at = choose(open_screen("market_pulse"), "Borough", "Brooklyn")
    fig = figure_with(at, "Dollar volume")
    assert abs(numbers(fig.data[0].y)[-1] - j["dollar_volume"].iloc[-1]) < 1
    assert tile(at, "Jan–Sep dollar volume").value == f"${j['dollar_volume'].iloc[-1] / 1e9:,.1f}B"
    # The quarterly chart redraws for Brooklyn too.
    q = metrics.quarterly_market(engine, "Brooklyn")
    deals = figure_with(at, "Deals").data[0]
    assert abs(numbers(deals.y)[-1] - q["deals"].iloc[-1] / q["deals"].iloc[0] * 100) < 1e-6
    assert "Brooklyn" in page_text(at)


def test_ac8_borough_chart_ignores_dropdown_and_shows_five(engine):
    manhattan = metrics.quarterly_market(engine, "Manhattan").iloc[-1]
    bronx = metrics.quarterly_market(engine, "Bronx").iloc[-1]
    assert (manhattan.deals, manhattan.median_price) == (3782, 1280000)  # spec AC-8
    assert (bronx.deals, bronx.median_price) == (881, 650000)

    at = open_screen("market_pulse")
    growth = figures(at)[2].data[0]
    for name, shown in zip(growth.y, numbers(growth.x)):
        q = metrics.quarterly_market(engine, name)["median_price"]
        assert abs(shown - (q.iloc[-1] / q.iloc[0] - 1)) < 1e-9
    before = [numbers(f.data[0].x) for f in figures(at)[2:]]
    assert len(before) == 1 and len(before[0]) == 5  # one chart, five boroughs
    choose(at, "Borough", "Queens")
    after = [numbers(f.data[0].x) for f in figures(at)[2:]]
    assert after == before  # the borough chart does not change
    text = page_text(at)
    for shown in ("3,782", "$1,280,000", "881", "$650,000"):
        assert shown in text  # Q3 2026 for Manhattan and the Bronx, in How we measured it
