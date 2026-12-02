"""Year selector on Property premiums (Issue #25)."""

from conftest import choose, figures, numbers, open_screen, page_text, tile

from dashboard import metrics

PICK_2023 = "Jan–Sep 2023"


def test_ac17_2023_selection_shows_store_buildings_162_83(engine):
    df = metrics.category_premiums(engine, 2023).sort_values("premium", ascending=False)
    assert df.iloc[0].category_name == "22 STORE BUILDINGS"
    assert round(df.iloc[0].premium * 100, 2) == 162.83  # spec AC-17

    at = choose(open_screen("property_premiums"), "Year", PICK_2023)
    names, values = list(figures(at)[0].data[0].y), numbers(figures(at)[0].data[0].x)
    assert names[0].startswith("Store Buildings") and abs(values[0] - df.iloc[0].premium) < 1e-9
    assert len(names) == 12
    assert tile(at, "Highest premium").delta == "+162.8%"
    assert PICK_2023 in page_text(at)


def test_ac19_year_selection_leaves_shift_and_new_construction_unchanged():
    at = open_screen("property_premiums")
    year_dropdown = [w for w in at.selectbox if w.label == "Year"][0]
    assert year_dropdown.value == "Jan–Sep 2026"  # the default is the latest year
    assert year_dropdown.options == [f"Jan–Sep {y}" for y in (2023, 2024, 2025, 2026)]
    before = [(list(t.y), numbers(t.x)) for f in figures(at)[1:] for t in f.data[:1]]
    choose(at, "Year", PICK_2023)
    after = [(list(t.y), numbers(t.x)) for f in figures(at)[1:] for t in f.data[:1]]
    assert len(before) == 2 and before == after
