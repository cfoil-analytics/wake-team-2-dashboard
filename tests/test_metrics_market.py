"""AC-1, AC-2, AC-8, AC-9: market deals and median price by quarter (Issue #7).

Each test compares what the screen's function returns with an independent
SQL query that reaches the same number a different way.
"""

import datetime

from conftest import scalar
from dashboard.metrics import jan_sep_market, quarterly_market

BOROUGHS = ["Manhattan", "Bronx", "Brooklyn", "Queens", "Staten Island"]

# The rows that count as market sales (spec.md, Metric definitions), Q1 2023
# to Q3 2026. Written here on its own so the tests do not borrow the app's SQL.
MARKET_ROWS = """
    SELECT s.sale_price, s.sale_date, s.borough_id, s.block
    FROM sale s
    JOIN building_class_category c ON c.category_id = s.category_id
    WHERE s.sale_price >= 50000
      AND c.category_name NOT IN ('44 CONDO PARKING', '47 CONDO NON-BUSINESS STORAGE')
      AND s.sale_date BETWEEN DATE '2023-01-01' AND DATE '2026-09-30'
"""


def _quarter(df, year, quarter):
    start = datetime.date(year, 3 * (quarter - 1) + 1, 1)
    row = df[df["quarter_start"] == start]
    assert len(row) == 1
    return row.iloc[0]


def test_ac1_quarterly_returns_15_quarters(engine):
    df = quarterly_market(engine)
    assert len(df) == 15
    assert df["quarter_start"].min() == datetime.date(2023, 1, 1)
    assert df["quarter_start"].max() == datetime.date(2026, 7, 1)


def test_ac2_q1_2023_and_q3_2026_deals_and_median(engine):
    df = quarterly_market(engine)
    q1_2023 = _quarter(df, 2023, 1)
    q3_2026 = _quarter(df, 2026, 3)
    assert int(q1_2023["deals"]) == 10280
    assert float(q1_2023["median_price"]) == 775000
    assert int(q3_2026["deals"]) == 11997
    assert float(q3_2026["median_price"]) == 915000


def test_ac8_borough_q3_2026_manhattan_and_bronx(engine):
    manhattan = _quarter(quarterly_market(engine, "Manhattan"), 2026, 3)
    bronx = _quarter(quarterly_market(engine, "Bronx"), 2026, 3)
    assert int(manhattan["deals"]) == 3782
    assert float(manhattan["median_price"]) == 1280000
    assert int(bronx["deals"]) == 881
    assert float(bronx["median_price"]) == 650000
    # The comparison chart needs all five boroughs, each with 15 quarters.
    for name in BOROUGHS:
        assert len(quarterly_market(engine, name)) == 15


def test_ac9_five_boroughs_sum_to_citywide_deals(engine):
    citywide = quarterly_market(engine).set_index("quarter_start")["deals"]
    total = sum(
        quarterly_market(engine, name).set_index("quarter_start")["deals"]
        for name in BOROUGHS
    )
    assert (total.astype(int) == citywide.astype(int)).all()


def test_quarterly_deals_reconcile_to_sql(engine):
    df = quarterly_market(engine)
    # Road two: every row counts 1 divided by the rows in its deal; the
    # median uses only rows that are alone in their deal (single-property).
    independent = scalar(engine, f"""
        SELECT ROUND(SUM(share)) FROM (
            SELECT 1.0 / COUNT(*) OVER (
                PARTITION BY sale_date, sale_price, borough_id, block) AS share
            FROM ({MARKET_ROWS}) m
        ) x
    """)
    assert int(df["deals"].sum()) == int(independent)

    singles_median = scalar(engine, f"""
        SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY sale_price)
        FROM (
            SELECT sale_price, COUNT(*) OVER (
                PARTITION BY sale_date, sale_price, borough_id, block) AS n
            FROM ({MARKET_ROWS}) m
            WHERE sale_date BETWEEN DATE '2024-10-01' AND DATE '2024-12-31'
        ) x WHERE n = 1
    """)
    q4_2024 = _quarter(df, 2024, 4)
    assert round(float(q4_2024["median_price"]), 2) == round(float(singles_median), 2)


def _year(df, year):
    row = df[df["year"] == year]
    assert len(row) == 1
    return row.iloc[0]


def test_ac3_jan_sep_2026_median_and_change(engine):
    df = jan_sep_market(engine)
    assert float(_year(df, 2026)["median_price"]) == 900000
    assert float(_year(df, 2025)["median_price"]) == 860000
    # +4.65% on Jan-Sep 2025 (a change is stored as a fraction: 0.0465)
    assert round(float(_year(df, 2026)["median_change"]) * 100, 2) == 4.65


def test_ac4_jan_sep_volume_and_yearly_changes(engine):
    df = jan_sep_market(engine)
    assert list(df["year"]) == [2023, 2024, 2025, 2026]
    billions = [round(float(v) / 1e9, 2) for v in df["dollar_volume"]]
    assert billions == [55.55, 56.65, 65.25, 70.70]
    changes = [round(float(_year(df, y)["volume_change"]) * 100, 2) for y in (2024, 2025, 2026)]
    assert changes == [1.97, 15.18, 8.35]
    # 2023 has no earlier year to compare with
    assert df["volume_change"].isna().iloc[0]


def test_ac5_brooklyn_jan_sep_2026_volume(engine):
    df = jan_sep_market(engine, "Brooklyn")
    assert round(float(_year(df, 2026)["dollar_volume"]) / 1e9, 2) == 17.48


def test_jan_sep_volume_reconciles_to_sql(engine):
    df = jan_sep_market(engine)
    # Road two: every row adds its price divided by the rows in its deal,
    # so each deal adds up to its price once.
    for year in (2023, 2024, 2025, 2026):
        independent = scalar(engine, f"""
            SELECT SUM(share) FROM (
                SELECT sale_price / COUNT(*) OVER (
                    PARTITION BY sale_date, sale_price, borough_id, block) AS share,
                    sale_date
                FROM ({MARKET_ROWS}) m
            ) x
            WHERE sale_date BETWEEN DATE '{year}-01-01' AND DATE '{year}-09-30'
        """)
        assert round(float(_year(df, year)["dollar_volume"]), 2) == round(float(independent), 2)
