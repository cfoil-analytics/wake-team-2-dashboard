"""Bundle-size toggle on Bulk deals (Issue #26)."""

from conftest import choose, figure_with, figures, numbers, open_screen, tile

from dashboard import metrics

LARGE = "Large bundles (6+)"
SMALL = "Small bundles (2–5)"
ALL = "All bulk deals"


def test_ac22_large_bundles_selection_shows_yearly_shares(engine):
    large = metrics.bulk_share_jan_sep(engine, "large")
    assert [round(v * 100, 1) for v in large["dollars_share"]] == [0.6, 0.5, 1.7, 0.3]  # spec AC-22

    at = open_screen("bulk_deals")
    toggle = [w for w in at.radio if w.label == "Bundle size"][0]
    assert toggle.value == ALL and toggle.options == [ALL, SMALL, LARGE]

    choose(at, "Bundle size", LARGE)
    fig = figure_with(at, "Large bundles")
    assert [t.name for t in fig.data] == ["Large bundles"]  # only the selected size is drawn
    assert numbers(fig.data[0].y) == list(large["dollars_share"])
    assert [a.text for a in fig.layout.annotations] == ["0.6%", "0.5%", "1.7%", "0.3%"]

    # The toggle applies to every figure on the screen.
    quarters = metrics.bulk_share_by_quarter(engine, "large")
    assert tile(at, "Bulk share of dollars, Jan–Sep 2026").value == f"{large['dollars_share'].iloc[-1]:.1%}"
    dollars = figure_with(at, "Share of dollars").data[0]
    assert numbers(dollars.y) == list(quarters["dollars_share"])
    boroughs = metrics.bulk_dollars_by_borough(engine, "large")
    assert abs(sum(numbers(figures(at)[2].data[0].x)) - boroughs["bulk_dollars"].sum()) < 1
    categories = metrics.bulk_dollars_by_category(engine, "large")
    assert abs(sum(numbers(figures(at)[3].data[0].x)) - categories["bulk_dollars"].sum()) < 1

    # Back to all bulk deals: two lines again.
    choose(at, "Bundle size", ALL)
    assert [t.name for t in figure_with(at, "Large bundles").data] == ["Small bundles", "Large bundles"]


def test_small_bundles_selection_shows_only_small_line(engine):
    small = metrics.bulk_share_jan_sep(engine, "small")
    at = choose(open_screen("bulk_deals"), "Bundle size", SMALL)
    fig = figure_with(at, "Small bundles")
    assert [t.name for t in fig.data] == ["Small bundles"]
    assert numbers(fig.data[0].y) == list(small["dollars_share"])
