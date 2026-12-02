"""Market pulse screen, questions 1 to 3 (Issue #18).

AC-1, AC-2 (question 1) and AC-4 (question 2) with "All boroughs".
"""

from conftest import figure_with, numbers, open_screen, page_text, tile

from dashboard import metrics


def test_ac1_market_pulse_chart_shows_15_quarters():
    at = open_screen("market_pulse")
    quarters = list(figure_with(at, "Deals").data[0].x)
    assert len(quarters) == 15
    assert quarters[0] == "Q1 2023"
    assert quarters[-1] == "Q3 2026"


def test_ac2_market_pulse_tiles_match_data_layer(engine):
    q = metrics.quarterly_market(engine)
    first, last = q.iloc[0], q.iloc[-1]
    assert (int(first.deals), int(first.median_price)) == (10280, 775000)  # spec AC-2
    assert (int(last.deals), int(last.median_price)) == (11997, 915000)

    at = open_screen("market_pulse")
    deals = tile(at, "Deals, Q3 2026")
    price = tile(at, "Median price, Q3 2026")
    assert deals.value == f"{int(last.deals):,}"
    assert deals.delta == f"{last.deals / first.deals - 1:+.1%} since Q1 2023"
    assert price.value == f"${int(last.median_price):,}"
    assert price.delta == f"{last.median_price / first.median_price - 1:+.1%} since Q1 2023"
    # The Q1 2023 starting numbers are written under the chart's headline.
    text = page_text(at)
    assert "10,280" in text and "$775,000" in text


def test_ac4_market_pulse_dollar_volume_matches_data_layer(engine):
    j = metrics.jan_sep_market(engine)
    billions = [round(v / 1e9, 2) for v in j["dollar_volume"]]
    assert billions == [55.55, 56.65, 65.25, 70.70]  # spec AC-4

    at = open_screen("market_pulse")
    fig = figure_with(at, "Dollar volume")
    assert list(fig.data[0].x) == ["2023", "2024", "2025", "2026"]
    assert [round(v, 0) for v in numbers(fig.data[0].y)] == [round(float(v), 0) for v in j["dollar_volume"]]
    # Each point is labeled with its value and, after 2023, the change on the year before.
    labels = [a.text for a in fig.layout.annotations]
    expected = [f"${j.dollar_volume.iloc[0] / 1e9:,.1f}B"] + [
        f"${v / 1e9:,.1f}B ({c:+.1%})" for v, c in zip(j.dollar_volume.iloc[1:], j.volume_change.iloc[1:])
    ]
    assert labels == expected
    tile_ = tile(at, "Jan–Sep dollar volume")
    assert tile_.value == f"${j.dollar_volume.iloc[-1] / 1e9:,.1f}B"
    assert tile_.delta == f"{j.volume_change.iloc[-1]:+.1%} vs 2025"
