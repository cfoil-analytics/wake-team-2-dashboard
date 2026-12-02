"""AC-6: market-sale and deal rules, grand totals (Issue #6).

Each test compares what the screen's function returns with an independent
SQL query that reaches the same number a different way.
"""

from conftest import scalar
from dashboard.metrics import deal_totals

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


def test_ac6_total_dollar_volume_reconciles_to_sql(engine):
    on_screen = float(deal_totals(engine)["dollar_volume"].iloc[0])
    # Road two: every row gives its price divided by the rows in its deal,
    # so each deal adds up to exactly its price once.
    independent = scalar(engine, f"""
        SELECT SUM(share) FROM (
            SELECT sale_price / COUNT(*) OVER (
                PARTITION BY sale_date, sale_price, borough_id, block) AS share
            FROM ({MARKET_ROWS}) m
        ) x
    """)
    assert round(on_screen, 2) == round(float(independent), 2)
    # The figure the committee sees: $313.33B.
    assert round(on_screen / 1e9, 2) == 313.33


def test_ac6_deal_count_177904_from_186829_sale_rows(engine):
    row = deal_totals(engine).iloc[0]
    rows_sql = scalar(engine, f"SELECT COUNT(*) FROM ({MARKET_ROWS}) m")
    # Road two: each row counts 1 divided by the rows in its deal.
    deals_sql = scalar(engine, f"""
        SELECT ROUND(SUM(share)) FROM (
            SELECT 1.0 / COUNT(*) OVER (
                PARTITION BY sale_date, sale_price, borough_id, block) AS share
            FROM ({MARKET_ROWS}) m
        ) x
    """)
    assert int(row["sale_rows"]) == int(rows_sql) == 186829
    assert int(row["deals"]) == int(deals_sql) == 177904


def test_ac6_bulk_deal_counted_once_not_per_row(engine):
    on_screen = float(deal_totals(engine)["dollar_volume"].iloc[0])
    row_total = float(scalar(engine, f"SELECT SUM(sale_price) FROM ({MARKET_ROWS}) m"))
    # Road three: keep only the first row of each deal, then add up.
    first_rows = scalar(engine, f"""
        SELECT SUM(sale_price) FROM (
            SELECT sale_price, ROW_NUMBER() OVER (
                PARTITION BY sale_date, sale_price, borough_id, block
                ORDER BY sale_date) AS n
            FROM ({MARKET_ROWS}) m
        ) x WHERE n = 1
    """)
    assert round(on_screen, 2) == round(float(first_rows), 2)
    # Adding up every row would count each bulk deal once per property.
    assert on_screen < row_total
    assert round(row_total / 1e9, 1) == 445.7
