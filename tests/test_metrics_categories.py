"""AC-16 to AC-18: category median price and premium (Issue #11).

Each test compares what the screen's function returns with an independent
SQL query that reaches the same number a different way.

Category names are stored with their code and in capitals
("22 STORE BUILDINGS"); the screen will tidy them for display.
"""

from conftest import scalar
from dashboard.metrics import category_premiums, new_construction_premium, premium_shift

# Single-property market deals: a market-sale row that is alone in its deal.
# Written here on its own so the tests do not borrow the app's SQL.
SINGLES = """
    SELECT x.sale_price, x.sale_date, x.category_id
    FROM (
        SELECT s.sale_price, s.sale_date, s.category_id,
               COUNT(*) OVER (
                   PARTITION BY s.sale_date, s.sale_price, s.borough_id, s.block) AS n
        FROM sale s
        JOIN building_class_category c ON c.category_id = s.category_id
        WHERE s.sale_price >= 50000
          AND c.category_name NOT IN ('44 CONDO PARKING', '47 CONDO NON-BUSINESS STORAGE')
          AND s.sale_date BETWEEN DATE '2023-01-01' AND DATE '2026-09-30'
    ) x
    WHERE x.n = 1
"""


def _row(df, name):
    row = df[df["category_name"] == name]
    assert len(row) == 1
    return row.iloc[0]


def test_ac16_12_categories_store_buildings_top_walkup_coops_bottom(engine):
    df = category_premiums(engine, 2026).sort_values("premium")
    assert len(df) == 12
    assert df.iloc[-1]["category_name"] == "22 STORE BUILDINGS"
    assert round(float(df.iloc[-1]["premium"]) * 100, 2) == 192.22
    assert df.iloc[0]["category_name"] == "09 COOPS - WALKUP APARTMENTS"
    assert round(float(df.iloc[0]["premium"]) * 100, 2) == -55.83


def test_ac17_2023_store_buildings_premium(engine):
    row = _row(category_premiums(engine, 2023), "22 STORE BUILDINGS")
    assert round(float(row["premium"]) * 100, 2) == 162.83


def test_ac18_top_premium_is_store_buildings(engine):
    top = category_premiums(engine, 2026).sort_values("premium").iloc[-1]
    assert top["category_name"] == "22 STORE BUILDINGS"
    assert round(float(top["premium"]) * 100, 2) == 192.22


def test_category_median_reconciles_to_sql(engine):
    df = category_premiums(engine, 2026)
    row = _row(df, "22 STORE BUILDINGS")
    jan_sep = "sale_date BETWEEN DATE '2026-01-01' AND DATE '2026-09-30'"
    category_median = scalar(engine, f"""
        SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY sale_price)
        FROM ({SINGLES}) s JOIN building_class_category c USING (category_id)
        WHERE c.category_name = '22 STORE BUILDINGS' AND {jan_sep}
    """)
    market_median = scalar(engine, f"""
        SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY sale_price)
        FROM ({SINGLES}) s WHERE {jan_sep}
    """)
    assert float(row["category_median"]) == float(category_median)
    assert float(row["market_median"]) == float(market_median) == 900000
    assert round(float(row["premium"]), 6) == round(
        float(category_median) / float(market_median) - 1, 6
    )
    # Major categories: 1,500 or more single-property deals over the whole period.
    major = scalar(engine, f"""
        SELECT COUNT(*) FROM (
            SELECT category_id FROM ({SINGLES}) s GROUP BY category_id HAVING COUNT(*) >= 1500
        ) m
    """)
    assert len(df) == int(major) == 12


def test_ac19_largest_rise_store_buildings_and_fall_walkup_rentals(engine):
    df = premium_shift(engine).sort_values("shift_points")
    assert len(df) == 12
    assert df.iloc[-1]["category_name"] == "22 STORE BUILDINGS"
    assert round(float(df.iloc[-1]["shift_points"]), 2) == 29.39
    assert df.iloc[0]["category_name"] == "07 RENTALS - WALKUP APARTMENTS"
    assert round(float(df.iloc[0]["shift_points"]), 2) == -28.19


def test_premium_shift_equals_2026_minus_2023_premium(engine):
    df = premium_shift(engine)
    row = df[df["category_name"] == "07 RENTALS - WALKUP APARTMENTS"].iloc[0]

    def premium(year):
        jan_sep = f"sale_date BETWEEN DATE '{year}-01-01' AND DATE '{year}-09-30'"
        category = scalar(engine, f"""
            SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY sale_price)
            FROM ({SINGLES}) s JOIN building_class_category c USING (category_id)
            WHERE c.category_name = '07 RENTALS - WALKUP APARTMENTS' AND {jan_sep}
        """)
        market = scalar(engine, f"""
            SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY sale_price)
            FROM ({SINGLES}) s WHERE {jan_sep}
        """)
        return float(category) / float(market) - 1

    # Shift is in percentage points: 0.1 apart is 10 points.
    expected = (premium(2026) - premium(2023)) * 100
    assert round(float(row["shift_points"]), 4) == round(expected, 4)

# Single-property market deals with a believable year built (1800 up to the
# sale year), for the new-construction figures.
BUILT = f"""
    SELECT x.sale_price, x.category_id, x.year_built
    FROM (
        SELECT s.sale_price, s.category_id, s.year_built, s.sale_date,
               COUNT(*) OVER (
                   PARTITION BY s.sale_date, s.sale_price, s.borough_id, s.block) AS n
        FROM sale s
        JOIN building_class_category c ON c.category_id = s.category_id
        WHERE s.sale_price >= 50000
          AND c.category_name NOT IN ('44 CONDO PARKING', '47 CONDO NON-BUSINESS STORAGE')
          AND s.sale_date BETWEEN DATE '2023-01-01' AND DATE '2026-09-30'
    ) x
    WHERE x.n = 1 AND x.year_built BETWEEN 1800 AND EXTRACT(YEAR FROM x.sale_date)
"""


def test_ac20_8_categories_values_and_no_elevator_coops(engine):
    df = new_construction_premium(engine).sort_values("premium")
    assert len(df) == 8
    assert "10 COOPS - ELEVATOR APARTMENTS" not in set(df["category_name"])
    assert df.iloc[-1]["category_name"] == "12 CONDOS - WALKUP APARTMENTS"
    assert round(float(df.iloc[-1]["premium"]) * 100, 2) == 50.84
    assert df.iloc[0]["category_name"] == "15 CONDOS - 2-10 UNIT RESIDENTIAL"
    assert round(float(df.iloc[0]["premium"]) * 100, 2) == -19.43
    elevator = df[df["category_name"] == "13 CONDOS - ELEVATOR APARTMENTS"].iloc[0]
    assert round(float(elevator["premium"]) * 100, 2) == 19.63


def test_new_construction_returns_both_medians(engine):
    df = new_construction_premium(engine)
    assert (df["deals_new"] >= 100).all() and (df["deals_old"] >= 100).all()
    expected = df["median_new"] / df["median_old"] - 1
    assert ((df["premium"] - expected).abs() < 1e-9).all()


def test_new_construction_reconciles_to_sql(engine):
    df = new_construction_premium(engine)
    row = df[df["category_name"] == "13 CONDOS - ELEVATOR APARTMENTS"].iloc[0]
    for column, test in (("median_new", ">= 2015"), ("median_old", "< 2015")):
        independent = scalar(engine, f"""
            SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY sale_price)
            FROM ({BUILT}) b JOIN building_class_category c USING (category_id)
            WHERE c.category_name = '13 CONDOS - ELEVATOR APARTMENTS'
              AND b.year_built {test}
        """)
        assert float(row[column]) == float(independent)
    deals_new = scalar(engine, f"""
        SELECT COUNT(*) FROM ({BUILT}) b JOIN building_class_category c USING (category_id)
        WHERE c.category_name = '13 CONDOS - ELEVATOR APARTMENTS' AND b.year_built >= 2015
    """)
    assert int(row["deals_new"]) == int(deals_new)

def test_category_momentum_reconciles_to_sql(engine):
    from dashboard.metrics import category_momentum

    df = category_momentum(engine)
    assert len(df) == 12
    for row in df.itertuples():
        for year, shown in ((2025, row.deals_prior), (2026, row.deals_latest)):
            expected = scalar(engine, f"""
                SELECT COUNT(*) FROM (
                    SELECT 1 FROM sale s JOIN building_class_category c USING (category_id)
                    WHERE s.sale_price >= 50000
                      AND c.category_name NOT IN ('44 CONDO PARKING', '47 CONDO NON-BUSINESS STORAGE')
                      AND s.sale_date BETWEEN DATE '{year}-01-01' AND DATE '{year}-09-30'
                    GROUP BY s.sale_date, s.sale_price, s.borough_id, s.block
                    HAVING COUNT(DISTINCT c.category_name) = 1
                       AND MIN(c.category_name) = '{row.category_name}') d""")
            assert shown == expected
        medians = [scalar(engine, f"""
            SELECT PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY q.sale_price)
            FROM ({SINGLES}) q JOIN building_class_category c USING (category_id)
            WHERE c.category_name = '{row.category_name}'
              AND q.sale_date BETWEEN DATE '{year}-01-01' AND DATE '{year}-09-30'""")
            for year in (2025, 2026)]
        assert abs(row.price_change - (float(medians[1]) / float(medians[0]) - 1)) < 1e-9
        both = (row.deal_change > 0, row.price_change > 0)
        assert row.momentum_group == {(True, True): "Gaining", (False, False): "Losing"}.get(both, "Mixed")
