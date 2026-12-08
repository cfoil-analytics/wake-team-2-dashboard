"""Borough dropdown on Neighborhood momentum (Issue #24)."""

from conftest import choose, figures, open_screen

from dashboard import metrics


def _every_name_on_screen(at) -> set[str]:
    """Every neighborhood the screen shows: ranking bars, scatter dots, the table."""
    names = set()
    for fig in figures(at):
        for trace in fig.data:
            if trace.y is not None and not isinstance(trace.y, dict):
                names.update(str(v) for v in trace.y)
            if trace.text is not None and not isinstance(trace.text, str):
                names.update(str(v) for v in trace.text)
    for table in at.dataframe:
        names.update(table.value["Neighborhood"])
    return names


def test_ac11_ineligible_neighborhood_in_no_ranking_on_screen(engine):
    # Independent of the data layer: a neighborhood with fewer than 50 market sale
    # rows in the latest 12 months has fewer than 50 deals, so it is not eligible.
    small = metrics.read_sql(engine, """
        SELECT n.neighborhood_name, COUNT(*) AS sale_rows
        FROM sale s JOIN neighborhood n ON n.neighborhood_id = s.neighborhood_id
        WHERE s.sale_price >= 50000 AND s.sale_date BETWEEN DATE '2025-10-01' AND DATE '2026-09-30'
        GROUP BY n.neighborhood_name HAVING COUNT(*) < 50
        ORDER BY COUNT(*) DESC LIMIT 5
    """)
    assert len(small) > 0
    ineligible = {name.title() for name in small["neighborhood_name"]}

    eligible = metrics.neighborhood_momentum(engine)
    assert not ineligible & {n.title() for n in eligible["neighborhood_name"]}

    at = open_screen("neighborhood_momentum")
    assert not ineligible & _every_name_on_screen(at)


def test_ac12_staten_island_selection_only_staten_island(engine):
    # spec.md AC-12 says 28 eligible Staten Island neighborhoods; the data gives 27
    # (parked for the Spec Lead, see Issue #9). This test follows the data layer.
    eligible = metrics.neighborhood_change(engine, "Staten Island")
    island = {n.title() for n in eligible["neighborhood_name"]}
    assert 0 < len(island) < 28

    at = choose(open_screen("neighborhood_momentum"), "Borough", "Staten Island")
    for fig in figures(at)[1:3]:
        names = list(fig.data[0].y)
        assert len(names) == len(set(names)) == 20  # 27 qualify, so top 10 and bottom 10, no repeats
        assert set(names) <= island
    scatter_names = {str(v) for t in figures(at)[0].data for v in t.text}
    assert scatter_names == island
    assert f"{len(island)} eligible" in " ".join(e.value for e in at.caption)
