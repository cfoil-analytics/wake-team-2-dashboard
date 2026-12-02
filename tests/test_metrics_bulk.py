"""AC-21: bulk share of deals and dollars by quarter (Issue #14).

A bulk deal is one sale covering two or more properties: a small bundle has
2 to 5, a large bundle 6 or more. Each test compares what the screen's
function returns with an independent SQL query that reaches the same number
a different way.
"""

import datetime

import pytest

from conftest import scalar
from dashboard.metrics import bulk_share_by_quarter

# Every market-sale row with the number of rows in its deal (n). Written here
# on its own so the tests do not borrow the app's SQL.
ROWS = """
    SELECT s.sale_price, s.sale_date, s.borough_id, s.category_id,
           COUNT(*) OVER (
               PARTITION BY s.sale_date, s.sale_price, s.borough_id, s.block) AS n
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


def test_ac21_q1_2023_and_q3_2026_bulk_shares(engine):
    df = bulk_share_by_quarter(engine)
    assert len(df) == 15
    q1_2023 = _quarter(df, 2023, 1)
    q3_2026 = _quarter(df, 2026, 3)
    assert round(float(q1_2023["deals_share"]) * 100, 2) == 2.48
    assert round(float(q1_2023["dollars_share"]) * 100, 2) == 9.05
    assert round(float(q3_2026["deals_share"]) * 100, 2) == 2.22
    assert round(float(q3_2026["dollars_share"]) * 100, 2) == 6.92


@pytest.mark.parametrize("bundle, low, high", [("all", 2, 10**6), ("small", 2, 5), ("large", 6, 10**6)])
def test_bulk_share_by_quarter_reconciles_to_sql(engine, bundle, low, high):
    df = bulk_share_by_quarter(engine, bundle)
    row = _quarter(df, 2023, 1)
    # Road two: each row counts 1/n of a deal and sale_price/n of the dollars.
    deals, dollars = (
        float(scalar(engine, f"""
            SELECT SUM({part}) FILTER (WHERE n BETWEEN {low} AND {high})
                   / SUM({part})
            FROM ({ROWS}) r
            WHERE sale_date BETWEEN DATE '2023-01-01' AND DATE '2023-03-31'
        """))
        for part in ("1.0 / n", "sale_price / n")
    )
    assert round(float(row["deals_share"]), 6) == round(deals, 6)
    assert round(float(row["dollars_share"]), 6) == round(dollars, 6)


def test_small_and_large_bundles_add_up_to_all_bulk(engine):
    small = bulk_share_by_quarter(engine, "small").set_index("quarter_start")
    large = bulk_share_by_quarter(engine, "large").set_index("quarter_start")
    both = bulk_share_by_quarter(engine, "all").set_index("quarter_start")
    for column in ("deals_share", "dollars_share"):
        gap = (small[column] + large[column] - both[column]).abs()
        assert (gap < 1e-9).all()
