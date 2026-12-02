"""AC-10 to AC-13: neighborhood deal change and price change (Issue #9).

Each test compares what the screen's function returns with an independent
SQL query that reaches the same number a different way.

Names in the database are stored in capitals (ARDEN HEIGHTS); the screen
will tidy them for display.
"""

from conftest import scalar
from dashboard.metrics import neighborhood_change, neighborhood_momentum, read_sql

# Latest 12 months and the 12 months before (spec.md, Periods).
LATEST = "sale_date BETWEEN DATE '2025-10-01' AND DATE '2026-09-30'"
PRIOR = "sale_date BETWEEN DATE '2024-10-01' AND DATE '2025-09-30'"

# Every market-sale row with its deal share (1 divided by the rows in its
# deal), written here on its own so the tests do not borrow the app's SQL.
SHARES = """
    SELECT s.neighborhood_id, s.sale_date,
           1.0 / COUNT(*) OVER (
               PARTITION BY s.sale_date, s.sale_price, s.borough_id, s.block) AS share
    FROM sale s
    JOIN building_class_category c ON c.category_id = s.category_id
    WHERE s.sale_price >= 50000
      AND c.category_name NOT IN ('44 CONDO PARKING', '47 CONDO NON-BUSINESS STORAGE')
      AND s.sale_date BETWEEN DATE '2023-01-01' AND DATE '2026-09-30'
"""

ELIGIBLE = f"""
    SELECT neighborhood_id FROM ({SHARES}) r
    GROUP BY neighborhood_id
    HAVING ROUND(SUM(share) FILTER (WHERE {LATEST})) >= 50
       AND ROUND(SUM(share) FILTER (WHERE {PRIOR})) >= 50
"""


def test_ac10_191_eligible_top_and_bottom_deal_change(engine):
    df = neighborhood_change(engine).sort_values("deal_change")
    assert len(df) == 191
    assert len(df) >= 20  # room for a top 10 and a bottom 10
    assert df.iloc[-1]["neighborhood_name"] == "ARDEN HEIGHTS"
    assert round(float(df.iloc[-1]["deal_change"]) * 100, 2) == 81.82
    assert df.iloc[0]["neighborhood_name"] == "SOUTH BEACH"
    assert round(float(df.iloc[0]["deal_change"]) * 100, 2) == -38.16


def test_ac11_under_50_deals_never_ranked(engine):
    df = neighborhood_change(engine)
    assert (df["deals_latest"] >= 50).all()
    assert (df["deals_prior"] >= 50).all()
    # Road two: count the eligible neighborhoods from the deal shares.
    assert len(df) == int(scalar(engine, f"SELECT COUNT(*) FROM ({ELIGIBLE}) e")) == 191


def test_ac12_staten_island_all_ranked_in_borough(engine):
    df = neighborhood_change(engine, "Staten Island")
    assert len(df) > 0
    assert (df["borough_name"] == "Staten Island").all()
    in_borough = scalar(engine, f"""
        SELECT COUNT(*) FROM ({ELIGIBLE}) e
        JOIN neighborhood n ON n.neighborhood_id = e.neighborhood_id
        JOIN borough b ON b.borough_id = n.borough_id
        WHERE b.borough_name = 'Staten Island'
    """)
    # The data gives 27 eligible; spec.md AC-12 says 28 (parked, see the PR).
    assert len(df) == int(in_borough) == 27


def test_ac13_price_change_top_and_bottom(engine):
    df = neighborhood_change(engine).sort_values("price_change")
    assert df.iloc[-1]["neighborhood_name"] == "HOLLISWOOD"
    assert round(float(df.iloc[-1]["price_change"]) * 100, 2) == 97.05
    assert df.iloc[0]["neighborhood_name"] == "JAVITS CENTER"
    assert round(float(df.iloc[0]["price_change"]) * 100, 2) == -41.76


def test_neighborhood_change_reconciles_to_sql(engine):
    df = neighborhood_change(engine)
    row = df[df["neighborhood_name"] == "ARDEN HEIGHTS"].iloc[0]
    for column, period in (("deals_latest", LATEST), ("deals_prior", PRIOR)):
        independent = scalar(engine, f"""
            SELECT ROUND(SUM(share)) FROM ({SHARES}) r
            JOIN neighborhood n ON n.neighborhood_id = r.neighborhood_id
            WHERE n.neighborhood_name = 'ARDEN HEIGHTS' AND {period}
        """)
        assert int(row[column]) == int(independent)
    expected = float(row["deals_latest"]) / float(row["deals_prior"]) - 1
    assert round(float(row["deal_change"]), 6) == round(expected, 6)


# Road two for the groups: both changes worked out again in SQL, then each
# eligible neighborhood is sorted into Gaining, Losing or Mixed there.
GROUPS_SQL = f"""
    WITH r AS (
        SELECT s.neighborhood_id, s.sale_date, s.sale_price,
               COUNT(*) OVER (
                   PARTITION BY s.sale_date, s.sale_price, s.borough_id, s.block) AS n
        FROM sale s
        JOIN building_class_category c ON c.category_id = s.category_id
        WHERE s.sale_price >= 50000
          AND c.category_name NOT IN ('44 CONDO PARKING', '47 CONDO NON-BUSINESS STORAGE')
          AND s.sale_date BETWEEN DATE '2023-01-01' AND DATE '2026-09-30'
    ), per AS (
        SELECT neighborhood_id,
               SUM(1.0 / n) FILTER (WHERE {LATEST}) AS l,
               SUM(1.0 / n) FILTER (WHERE {PRIOR}) AS p,
               percentile_cont(0.5) WITHIN GROUP (ORDER BY sale_price)
                   FILTER (WHERE {LATEST} AND n = 1) AS ml,
               percentile_cont(0.5) WITHIN GROUP (ORDER BY sale_price)
                   FILTER (WHERE {PRIOR} AND n = 1) AS mp
        FROM r GROUP BY neighborhood_id
    )
    SELECT CASE WHEN ROUND(l) > ROUND(p) AND ml > mp THEN 'Gaining'
                WHEN ROUND(l) < ROUND(p) AND ml < mp THEN 'Losing'
                ELSE 'Mixed' END AS grp,
           COUNT(*) AS neighborhoods
    FROM per
    WHERE ROUND(l) >= 50 AND ROUND(p) >= 50
    GROUP BY 1
"""


def _counts(df):
    return df["momentum_group"].value_counts().to_dict()


def test_ac14_gaining_losing_mixed_51_25_115(engine):
    counts = _counts(neighborhood_momentum(engine))
    assert counts == {"Gaining": 51, "Losing": 25, "Mixed": 115}


def test_ac15_gaining_and_losing_counts_for_overview(engine):
    counts = _counts(neighborhood_momentum(engine))
    assert (counts["Gaining"], counts["Losing"]) == (51, 25)


def test_momentum_groups_add_up_to_eligible(engine):
    df = neighborhood_momentum(engine)
    assert len(df) == len(neighborhood_change(engine)) == 191
    independent = read_sql(engine, GROUPS_SQL).set_index("grp")["neighborhoods"].to_dict()
    assert _counts(df) == {k: int(v) for k, v in independent.items()}