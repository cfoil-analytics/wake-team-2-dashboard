"""Bulk deals screen, questions 10 to 12 (Issue #21), "All bulk deals"."""

from conftest import figure_with, figures, numbers, open_screen, page_text, tile

from dashboard import metrics


def test_ac21_bulk_view_quarter_shares(engine):
    q = metrics.bulk_share_by_quarter(engine, "all")
    first, last = q.iloc[0], q.iloc[-1]
    assert [round(first.deals_share * 100, 2), round(first.dollars_share * 100, 2)] == [2.48, 9.05]  # spec AC-21
    assert [round(last.deals_share * 100, 2), round(last.dollars_share * 100, 2)] == [2.22, 6.92]

    at = open_screen("bulk_deals")
    fig = figure_with(at, "Share of dollars")
    lines = {trace.name: trace for trace in fig.data}
    dollars, deals = lines["Share of dollars"], lines["Share of deals"]
    assert len(dollars.x) == 15 and dollars.x[0] == "Q1 2023" and dollars.x[-1] == "Q3 2026"
    assert numbers(dollars.y) == list(q["dollars_share"])
    assert numbers(deals.y) == list(q["deals_share"])
    j = metrics.bulk_share_jan_sep(engine, "all").set_index("year")
    assert tile(at, "Bulk share of deals, Jan–Sep 2026").value == f"{j.loc[2026, 'deals_share']:.1%}"
    assert tile(at, "Bulk share of dollars, Jan–Sep 2026").value == f"{j.loc[2026, 'dollars_share']:.1%}"
    text = page_text(at)
    assert f"{first.dollars_share:.1%} of dollars" in text and f"{last.dollars_share:.1%} of dollars" in text


def test_ac22_bulk_view_yearly_shares_all_bulk(engine):
    j = metrics.bulk_share_jan_sep(engine, "all")
    assert [round(v * 100, 1) for v in j["dollars_share"]] == [7.2, 8.0, 10.0, 8.8]  # spec AC-22

    at = open_screen("bulk_deals")
    small = metrics.bulk_share_jan_sep(engine, "small")
    large = metrics.bulk_share_jan_sep(engine, "large")
    fig = figure_with(at, "Large bundles")
    assert list(figure_with(at, "Small bundles").data[0].x) == ["2023", "2024", "2025", "2026"]
    assert numbers(fig.data[0].y) == list(small["dollars_share"])
    assert numbers(fig.data[1].y) == list(large["dollars_share"])
    text = page_text(at)
    for shown in ("7.2%", "8.0%", "10.0%", "8.8%"):
        assert shown in text  # the all-bulk total for each year, under the headline


def test_ac24_bulk_view_borough_and_category_totals(engine):
    boroughs = metrics.bulk_dollars_by_borough(engine, "all")
    categories = metrics.bulk_dollars_by_category(engine, "all")
    total = float(boroughs["bulk_dollars"].sum())
    assert round(total / 1e9, 2) == 28.15  # spec AC-24
    assert round(float(categories["bulk_dollars"].sum()) / 1e9, 2) == 28.15
    assert round(float(boroughs.set_index("borough_name").loc["Manhattan", "bulk_dollars"]) / 1e9, 2) == 16.13
    mixed = float(categories.set_index("category_name").loc["Mixed", "bulk_dollars"])
    assert round(mixed / 1e9, 2) == 13.56

    at = open_screen("bulk_deals")
    by_borough = figures(at)[2]
    names, values = list(by_borough.data[0].y), numbers(by_borough.data[0].x)
    assert names[0] == "Manhattan" and abs(sum(values) - total) < 1
    by_category = figures(at)[3]
    cat_names, cat_values = list(by_category.data[0].y), numbers(by_category.data[0].x)
    assert cat_names[0] == "Mixed" and abs(cat_values[0] - mixed) < 1
    assert cat_names[-1] == "All other categories"
    assert abs(sum(cat_values) - total) < 1  # the category rows add up to the bulk total
    assert tile(at, "Bulk dollars, all quarters").value == "$28.15B"
