"""Neighborhood momentum screen, questions 4 to 6 (Issue #19), "All boroughs"."""

from conftest import figures, numbers, open_screen, page_text, tile

from dashboard import metrics


def _extremes(fig):
    """(names, values) of a diverging chart, top of the ranking first."""
    return list(fig.data[0].y), numbers(fig.data[0].x)


def test_ac10_momentum_view_top_and_bottom_deal_change(engine):
    df = metrics.neighborhood_change(engine)
    assert len(df) == 191  # spec AC-10
    ranked = df.sort_values("deal_change", ascending=False)
    assert ranked.iloc[0].neighborhood_name == "ARDEN HEIGHTS"
    assert round(ranked.iloc[0].deal_change * 100, 2) == 81.82
    assert ranked.iloc[-1].neighborhood_name == "SOUTH BEACH"
    assert round(ranked.iloc[-1].deal_change * 100, 2) == -38.16

    at = open_screen("neighborhood_momentum")
    names, values = _extremes(figures(at)[0])
    assert len(names) == 20 and sum(v > 0 for v in values) == 10
    assert (names[0], names[-1]) == ("Arden Heights", "South Beach")
    assert abs(values[0] - ranked.iloc[0].deal_change) < 1e-9
    assert abs(values[-1] - ranked.iloc[-1].deal_change) < 1e-9
    assert "191" in page_text(at)
    assert tile(at, "Largest deal rise").value == "Arden Heights"
    assert tile(at, "Largest deal rise").delta == "+81.8%"
    assert tile(at, "Largest deal fall").value == "South Beach"
    assert tile(at, "Largest deal fall").delta == "-38.2%"


def test_ac13_momentum_view_price_change_extremes(engine):
    df = metrics.neighborhood_change(engine)
    ranked = df.sort_values("price_change", ascending=False)
    assert (ranked.iloc[0].neighborhood_name, ranked.iloc[-1].neighborhood_name) == ("HOLLISWOOD", "JAVITS CENTER")
    assert round(ranked.iloc[0].price_change * 100, 2) == 97.05  # spec AC-13
    assert round(ranked.iloc[-1].price_change * 100, 2) == -41.76

    at = open_screen("neighborhood_momentum")
    names, values = _extremes(figures(at)[1])
    assert len(names) == 20
    assert (names[0], names[-1]) == ("Holliswood", "Javits Center")
    assert abs(values[0] - ranked.iloc[0].price_change) < 1e-9
    assert abs(values[-1] - ranked.iloc[-1].price_change) < 1e-9
    assert tile(at, "Largest price rise").value == "Holliswood"
    assert tile(at, "Largest price fall").value == "Javits Center"


def test_ac14_momentum_view_group_counts(engine):
    df = metrics.neighborhood_momentum(engine)
    counts = df["momentum_group"].value_counts().to_dict()
    assert counts == {"Mixed": 115, "Gaining": 51, "Losing": 25}  # spec AC-14

    at = open_screen("neighborhood_momentum")
    assert tile(at, "Gaining").value == "51"
    assert tile(at, "Losing").value == "25"
    assert tile(at, "Mixed").value == "115"
    scatter = figures(at)[2]
    assert {t.name: len(numbers(t.x)) for t in scatter.data} == {"Gaining": 51, "Losing": 25, "Mixed": 115}
    assert "See all 191 neighborhoods" in [e.label for e in at.expander]
