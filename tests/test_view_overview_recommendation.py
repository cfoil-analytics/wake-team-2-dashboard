"""The insight boxes on the Overview (Make it yours)."""

import pytest
from conftest import open_screen, page_text
from sqlalchemy import text
from test_metrics_neighborhoods import LATEST, PRIOR, SHARES

from dashboard.metrics import momentum_shortlist, neighborhood_momentum

# Road two for the whole rule, in SQL: deal counts from deal shares, medians
# from single-property deals, then the group and the average of the changes.
SQL = f"""
WITH r AS (SELECT * FROM ({SHARES}) x),
n AS (
    SELECT neighborhood_id,
           ROUND(SUM(share) FILTER (WHERE {LATEST})) AS now_deals,
           ROUND(SUM(share) FILTER (WHERE {PRIOR})) AS old_deals
    FROM r GROUP BY neighborhood_id),
single AS (
    SELECT MIN(s.neighborhood_id) AS neighborhood_id, s.sale_date, s.sale_price
    FROM sale s JOIN building_class_category c USING (category_id)
    WHERE s.sale_price >= 50000
      AND c.category_name NOT IN ('44 CONDO PARKING', '47 CONDO NON-BUSINESS STORAGE')
    GROUP BY s.sale_date, s.sale_price, s.borough_id, s.block
    HAVING COUNT(*) = 1),
m AS (
    SELECT neighborhood_id,
           PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY sale_price) FILTER (WHERE {LATEST}) AS now_price,
           PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY sale_price) FILTER (WHERE {PRIOR}) AS old_price
    FROM single GROUP BY neighborhood_id),
c AS (
    SELECT h.neighborhood_name, n.now_deals, n.old_deals,
           (n.now_deals / n.old_deals - 1)::float8 AS d,
           (m.now_price / m.old_price - 1)::float8 AS p
    FROM n JOIN m USING (neighborhood_id) JOIN neighborhood h USING (neighborhood_id)
    WHERE n.now_deals >= 100 AND n.old_deals >= 100)
SELECT * FROM c WHERE SIGN(d) = :sign AND SIGN(p) = :sign
ORDER BY (d + p) / 2 * -:sign LIMIT 5
"""


def test_shortlists_reconcile_to_sql_and_show_on_screen(engine):
    momentum = neighborhood_momentum(engine)
    shown = page_text(open_screen("overview"))
    for group, sign, words in (("Gaining", 1, "Lean in"), ("Losing", -1, "Pull back")):
        with engine.connect() as conn:
            expected = conn.execute(text(SQL), {"sign": sign}).mappings().all()
        got = momentum_shortlist(momentum, group)
        assert list(got.neighborhood_name) == [e["neighborhood_name"] for e in expected]
        for row, e in zip(got.itertuples(), expected):
            assert (row.deals_latest, row.deals_prior) == (e["now_deals"], e["old_deals"])
            assert row.deal_change == pytest.approx(e["d"]) and row.price_change == pytest.approx(e["p"])
        line = next(l for l in shown.splitlines() if l.startswith(f"- {words}: "))
        assert line.upper().endswith(f"{expected[0]['neighborhood_name']}, {expected[1]['neighborhood_name']}")
    for bullet in ("Store Buildings sell 192% above typical", "Walkup Co-ops sell 56% below",
                   "Manhattan holds 57% of bulk money"):  # reconciled in the metrics tests
        assert bullet in shown
    assert "not a forecast" in shown
