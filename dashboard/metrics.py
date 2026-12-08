"""The data layer: one function for each figure the dashboard shows.

Each function takes the database engine and returns a small DataFrame. The
heavy work (joining, filtering, adding up) happens in SQL on the server, so
only the finished numbers travel to the app. Queries on the course server
stop after 30 seconds; aggregating in SQL keeps them well under that.

The screens in streamlit_app.py call these functions; the tests in tests/
call the same functions and check their answers against the database.

Add one function here for each figure your spec defines.
"""

import pandas as pd
import sqlalchemy
from sqlalchemy import text


def read_sql(engine: sqlalchemy.Engine, sql: str, params: dict | None = None) -> pd.DataFrame:
    """Run one read-only query and hand back the rows.

    Values from filters go in `params` (written `:name` in the SQL), never
    pasted into the SQL text.
    """
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn, params=params)


def about(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """What this database is, in one row. Every course database has it."""
    return read_sql(engine, "SELECT display_name, description, granularity FROM meta.about")


# The market-sale and deal rules from spec.md, written once. Put this in front
# of a query (it ends with a `deals` table: one row per deal with sale_date,
# sale_price, borough_id, block and n_rows, the properties in the deal) so
# every figure counts deals the same way.
DEALS_SQL = """
    WITH market_rows AS (
        -- market sale: $50,000 or more, no stand-alone parking or storage
        SELECT s.sale_date, s.sale_price, s.borough_id, s.block,
               s.neighborhood_id, s.category_id, s.year_built
        FROM sale s
        JOIN building_class_category c ON c.category_id = s.category_id
        WHERE s.sale_price >= 50000
          AND c.category_name NOT IN ('44 CONDO PARKING',
                                      '47 CONDO NON-BUSINESS STORAGE')
          AND s.sale_date BETWEEN DATE '2023-01-01' AND DATE '2026-09-30'
    ),
    deals AS (
        -- rows sharing date, price, borough and block are one deal; it takes
        -- its rows' neighborhood, and their category (empty = "Mixed")
        SELECT sale_date, sale_price, borough_id, block, COUNT(*) AS n_rows,
               MIN(neighborhood_id) AS neighborhood_id,
               CASE WHEN COUNT(DISTINCT category_id) = 1 THEN MIN(category_id) END
                   AS category_id,
               MIN(year_built) AS year_built  -- only meaningful when n_rows = 1
        FROM market_rows
        GROUP BY sale_date, sale_price, borough_id, block
    )
"""


def deal_totals(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """Grand totals for every market sale, Q1 2023 to Q3 2026, in one row.

    Columns: sale_rows (rows in `sale` that pass the market-sale rule),
    deals (those rows grouped into deals and counted once each), and
    dollar_volume (the sum of each deal's sale_price, each deal once).
    """
    sql = DEALS_SQL + """
        SELECT SUM(n_rows)::bigint AS sale_rows,
               COUNT(*)::bigint AS deals,
               SUM(sale_price)::numeric AS dollar_volume
        FROM deals
    """
    return read_sql(engine, sql)


def quarterly_market(engine: sqlalchemy.Engine, borough: str | None = None) -> pd.DataFrame:
    """Market deals and median sale price for each quarter, Q1 2023 to Q3 2026.

    One row per quarter, citywide, or for one borough when `borough` is given
    (for example "Manhattan"). Columns: quarter_start (first day of the
    quarter), deals (all deals counted once), and median_price (median of
    deal sale_price, single-property deals only).
    """
    sql = DEALS_SQL + """
        SELECT date_trunc('quarter', d.sale_date)::date AS quarter_start,
               COUNT(*) AS deals,
               -- the median uses single-property deals only (one row in the deal)
               percentile_cont(0.5) WITHIN GROUP (ORDER BY d.sale_price)
                   FILTER (WHERE d.n_rows = 1) AS median_price
        FROM deals d
        JOIN borough b ON b.borough_id = d.borough_id
        WHERE CAST(:borough AS text) IS NULL OR b.borough_name = :borough
        GROUP BY 1
        ORDER BY 1
    """
    return read_sql(engine, sql, {"borough": borough})


def jan_sep_market(engine: sqlalchemy.Engine, borough: str | None = None) -> pd.DataFrame:
    """Jan-Sep dollar volume and median price for 2023, 2024, 2025 and 2026.

    Jan-Sep is January 1 to September 30, so every year covers the same months.
    One row per year, citywide or for one borough (for example "Brooklyn").
    Columns: year, deals, dollar_volume (each deal counted once), median_price
    (single-property deals only), volume_change and median_change (a fraction
    against the year before: 0.0197 is +1.97%; empty for 2023).
    """
    sql = DEALS_SQL + """
        , yearly AS (
            SELECT EXTRACT(YEAR FROM d.sale_date)::int AS year,
                   COUNT(*) AS deals,
                   SUM(d.sale_price)::float8 AS dollar_volume,
                   -- the median uses single-property deals only (one row in the deal)
                   (percentile_cont(0.5) WITHIN GROUP (ORDER BY d.sale_price)
                       FILTER (WHERE d.n_rows = 1))::float8 AS median_price
            FROM deals d
            JOIN borough b ON b.borough_id = d.borough_id
            WHERE EXTRACT(MONTH FROM d.sale_date) <= 9
              AND (CAST(:borough AS text) IS NULL OR b.borough_name = :borough)
            GROUP BY 1
        )
        SELECT year, deals, dollar_volume, median_price,
               dollar_volume / LAG(dollar_volume) OVER (ORDER BY year) - 1 AS volume_change,
               median_price / LAG(median_price) OVER (ORDER BY year) - 1 AS median_change
        FROM yearly
        ORDER BY year
    """
    return read_sql(engine, sql, {"borough": borough})


def neighborhood_change(engine: sqlalchemy.Engine, borough: str | None = None) -> pd.DataFrame:
    """Deal change and price change for each eligible neighborhood.

    Compares the latest 12 months (2025-10-01 to 2026-09-30) with the 12 months
    before. A neighborhood is eligible, and so appears here, only with at least
    50 market deals in each period. One row per neighborhood, citywide or for
    one borough (for example "Staten Island"). Columns: neighborhood_name (as
    stored, in capitals), borough_name, deals_latest, deals_prior, deal_change,
    median_latest, median_prior (single-property deals only) and price_change.
    Changes are fractions: 0.8182 is +81.82%.
    """
    sql = DEALS_SQL + """
        , periods AS (
            SELECT neighborhood_id, n_rows, sale_price,
                   CASE WHEN sale_date BETWEEN DATE '2025-10-01' AND DATE '2026-09-30'
                        THEN 'latest'
                        WHEN sale_date BETWEEN DATE '2024-10-01' AND DATE '2025-09-30'
                        THEN 'prior' END AS period
            FROM deals
        ),
        per_neighborhood AS (
            SELECT neighborhood_id,
                   COUNT(*) FILTER (WHERE period = 'latest') AS deals_latest,
                   COUNT(*) FILTER (WHERE period = 'prior') AS deals_prior,
                   -- medians use single-property deals only (one row in the deal)
                   (percentile_cont(0.5) WITHIN GROUP (ORDER BY sale_price)
                       FILTER (WHERE period = 'latest' AND n_rows = 1))::float8
                       AS median_latest,
                   (percentile_cont(0.5) WITHIN GROUP (ORDER BY sale_price)
                       FILTER (WHERE period = 'prior' AND n_rows = 1))::float8
                       AS median_prior
            FROM periods
            WHERE period IS NOT NULL
            GROUP BY neighborhood_id
        )
        SELECT n.neighborhood_name, b.borough_name,
               p.deals_latest, p.deals_prior,
               p.deals_latest::float8 / p.deals_prior - 1 AS deal_change,
               p.median_latest, p.median_prior,
               p.median_latest / p.median_prior - 1 AS price_change
        FROM per_neighborhood p
        JOIN neighborhood n ON n.neighborhood_id = p.neighborhood_id
        JOIN borough b ON b.borough_id = n.borough_id
        WHERE p.deals_latest >= 50 AND p.deals_prior >= 50
          AND (CAST(:borough AS text) IS NULL OR b.borough_name = :borough)
        ORDER BY n.neighborhood_name
    """
    return read_sql(engine, sql, {"borough": borough})


def neighborhood_momentum(engine: sqlalchemy.Engine, borough: str | None = None) -> pd.DataFrame:
    """Each eligible neighborhood sorted into a momentum group.

    The same rows and columns as `neighborhood_change`, plus momentum_group:
    "Gaining" if deal change and price change are both above zero, "Losing"
    if both are below zero, otherwise "Mixed".
    """
    df = neighborhood_change(engine, borough)
    both_up = (df["deal_change"] > 0) & (df["price_change"] > 0)
    both_down = (df["deal_change"] < 0) & (df["price_change"] < 0)
    df["momentum_group"] = "Mixed"
    df.loc[both_up, "momentum_group"] = "Gaining"
    df.loc[both_down, "momentum_group"] = "Losing"
    return df



def momentum_shortlist(momentum: pd.DataFrame, group: str, size: int = 5, min_deals: int = 100) -> pd.DataFrame:
    """The neighborhoods to name for "Lean in" (Gaining) or "Pull back" (Losing).

    momentum: the rows of `neighborhood_momentum` (50+ deals in each period).
    Ranked by the average of deal change and price change: highest first for
    Gaining, lowest first for Losing. Only neighborhoods with at least
    min_deals deals in each period can be recommended.
    """
    rows = momentum[(momentum["momentum_group"] == group)
                    & (momentum[["deals_latest", "deals_prior"]].min(axis=1) >= min_deals)]
    score = (rows["deal_change"] + rows["price_change"]) / 2
    order = score.sort_values(ascending=group == "Losing").index[:size]
    return rows.loc[order].reset_index(drop=True)


def category_premiums(engine: sqlalchemy.Engine, year: int) -> pd.DataFrame:
    """Median price and premium for each major category in one Jan-Sep year.

    A major category has 1,500 or more single-property market deals from Q1 2023
    to Q3 2026. `year` is 2023, 2024, 2025 or 2026, and Jan-Sep means January 1
    to September 30. Medians use single-property deals only. One row per
    category. Columns: category_name (as stored, with its code, in capitals),
    category_median, market_median (all single-property deals that year) and
    premium (category median / market median - 1, a fraction: 1.9222 is +192.22%).
    """
    sql = DEALS_SQL + """
        , singles AS (
            -- single-property deals; a deal with mixed categories has none
            SELECT sale_date, sale_price, category_id
            FROM deals
            WHERE n_rows = 1 AND category_id IS NOT NULL
        ),
        major AS (
            SELECT category_id FROM singles GROUP BY category_id HAVING COUNT(*) >= 1500
        ),
        jan_sep AS (
            SELECT sale_price, category_id, EXTRACT(YEAR FROM sale_date)::int AS year
            FROM singles
            WHERE EXTRACT(MONTH FROM sale_date) <= 9
        ),
        market AS (
            SELECT year, percentile_cont(0.5) WITHIN GROUP (ORDER BY sale_price)
                       AS market_median
            FROM jan_sep GROUP BY year
        )
        SELECT j.year, c.category_name,
               (percentile_cont(0.5) WITHIN GROUP (ORDER BY j.sale_price))::float8
                   AS category_median,
               m.market_median::float8 AS market_median,
               (percentile_cont(0.5) WITHIN GROUP (ORDER BY j.sale_price)
                   / m.market_median - 1)::float8 AS premium
        FROM jan_sep j
        JOIN major USING (category_id)
        JOIN building_class_category c USING (category_id)
        JOIN market m ON m.year = j.year
        GROUP BY j.year, c.category_name, m.market_median
    """
    # All four years in one pass, then the requested one. (A `:year` filter
    # inside the SQL made the server's planner too slow for its 30 second limit.)
    df = read_sql(engine, sql)
    df = df[df["year"] == year].drop(columns="year")
    return df.sort_values("premium", ascending=False).reset_index(drop=True)

def category_momentum(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """Each major category sorted into a momentum group, Jan-Sep 2026 vs 2025.

    The neighborhood rule applied to property types: "Gaining" if the number of
    deals and the median price both rose, "Losing" if both fell, otherwise
    "Mixed". Deals are counted once each; medians use single-property deals.
    Columns: category_name, deals_latest, deals_prior, deal_change,
    price_change, momentum_group.
    """
    sql = DEALS_SQL + """
        , major AS (
            SELECT category_id FROM deals WHERE n_rows = 1
            GROUP BY category_id HAVING COUNT(*) >= 1500
        ),
        yearly AS (
            SELECT category_id, EXTRACT(YEAR FROM sale_date)::int AS year, COUNT(*) AS deals,
                   percentile_cont(0.5) WITHIN GROUP (ORDER BY sale_price)
                       FILTER (WHERE n_rows = 1) AS median_price
            FROM deals
            WHERE EXTRACT(MONTH FROM sale_date) <= 9
              AND EXTRACT(YEAR FROM sale_date) IN (2025, 2026)
            GROUP BY 1, 2
        )
        SELECT c.category_name, n.deals AS deals_latest, p.deals AS deals_prior,
               (n.deals::float8 / p.deals - 1) AS deal_change,
               (n.median_price / p.median_price - 1)::float8 AS price_change
        FROM major
        JOIN building_class_category c USING (category_id)
        JOIN yearly n ON n.category_id = major.category_id AND n.year = 2026
        JOIN yearly p ON p.category_id = major.category_id AND p.year = 2025
        ORDER BY c.category_name
    """
    df = read_sql(engine, sql)
    df["momentum_group"] = "Mixed"
    df.loc[(df["deal_change"] > 0) & (df["price_change"] > 0), "momentum_group"] = "Gaining"
    df.loc[(df["deal_change"] < 0) & (df["price_change"] < 0), "momentum_group"] = "Losing"
    return df


def premium_shift(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """How each major category's premium moved from Jan-Sep 2023 to Jan-Sep 2026.

    One row per major category. Columns: category_name, premium_2023,
    premium_2026 (fractions, as in `category_premiums`) and shift_points
    (2026 premium minus 2023 premium, in percentage points: 29.39 is +29.39).
    """
    first = category_premiums(engine, 2023)[["category_name", "premium"]]
    last = category_premiums(engine, 2026)[["category_name", "premium"]]
    df = first.merge(last, on="category_name", suffixes=("_2023", "_2026"))
    df["shift_points"] = (df["premium_2026"] - df["premium_2023"]) * 100
    return df.sort_values("shift_points", ascending=False).reset_index(drop=True)

def new_construction_premium(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """Do buildings built in 2015 or later sell for more, by category?

    Single-property deals, Q1 2023 to Q3 2026, in major categories, using only
    sales whose year built is between 1800 and the sale year. A category is
    shown only if both groups (built 2015 or later, built before 2015) have at
    least 100 deals. One row per category. Columns: category_name, deals_new,
    deals_old, median_new, median_old and premium (median_new / median_old - 1,
    a fraction: 0.1963 is +19.63%).
    """
    sql = DEALS_SQL + """
        , singles AS (
            SELECT sale_date, sale_price, category_id, year_built
            FROM deals
            WHERE n_rows = 1 AND category_id IS NOT NULL
        ),
        major AS (
            SELECT category_id FROM singles GROUP BY category_id HAVING COUNT(*) >= 1500
        ),
        built AS (
            -- a believable year built: 1800 up to the year of the sale
            SELECT sale_price, category_id, year_built FROM singles
            WHERE year_built BETWEEN 1800 AND EXTRACT(YEAR FROM sale_date)
        )
        SELECT c.category_name,
               COUNT(*) FILTER (WHERE b.year_built >= 2015) AS deals_new,
               COUNT(*) FILTER (WHERE b.year_built < 2015) AS deals_old,
               (percentile_cont(0.5) WITHIN GROUP (ORDER BY b.sale_price)
                   FILTER (WHERE b.year_built >= 2015))::float8 AS median_new,
               (percentile_cont(0.5) WITHIN GROUP (ORDER BY b.sale_price)
                   FILTER (WHERE b.year_built < 2015))::float8 AS median_old
        FROM built b
        JOIN major USING (category_id)
        JOIN building_class_category c USING (category_id)
        GROUP BY c.category_name
        HAVING COUNT(*) FILTER (WHERE b.year_built >= 2015) >= 100
           AND COUNT(*) FILTER (WHERE b.year_built < 2015) >= 100
    """
    df = read_sql(engine, sql)
    df["premium"] = df["median_new"] / df["median_old"] - 1
    return df.sort_values("premium", ascending=False).reset_index(drop=True)

# Bundle sizes for the bulk figures: the fewest and most properties in a deal.
BUNDLE_SIZES = {"all": (2, 1_000_000), "small": (2, 5), "large": (6, 1_000_000)}


def bulk_share_by_quarter(engine: sqlalchemy.Engine, bundle: str = "all") -> pd.DataFrame:
    """Bulk deals as a share of the market, for each quarter, Q1 2023 to Q3 2026.

    `bundle` picks which bulk deals count: "all" (2 or more properties),
    "small" (2 to 5) or "large" (6 or more). One row per quarter. Columns:
    quarter_start, deals_share (bulk deals / all market deals) and
    dollars_share (bulk dollars / all dollar volume), as fractions: 0.0248
    is 2.48%.
    """
    low, high = BUNDLE_SIZES[bundle]
    sql = DEALS_SQL + """
        SELECT date_trunc('quarter', sale_date)::date AS quarter_start,
               COUNT(*) FILTER (WHERE n_rows BETWEEN :low AND :high)::float8
                   / COUNT(*) AS deals_share,
               COALESCE(SUM(sale_price) FILTER (WHERE n_rows BETWEEN :low AND :high), 0)::float8
                   / SUM(sale_price)::float8 AS dollars_share
        FROM deals
        GROUP BY 1
        ORDER BY 1
    """
    return read_sql(engine, sql, {"low": low, "high": high})

def bulk_share_jan_sep(engine: sqlalchemy.Engine, bundle: str = "all") -> pd.DataFrame:
    """Bulk deals as a share of the market for Jan-Sep of 2023 to 2026.

    Jan-Sep is January 1 to September 30, so every year covers the same months.
    `bundle` is "all", "small" (2 to 5 properties) or "large" (6 or more). One
    row per year. Columns: year, deals_share and dollars_share, as fractions:
    0.088 is 8.8%.
    """
    low, high = BUNDLE_SIZES[bundle]
    sql = DEALS_SQL + """
        SELECT EXTRACT(YEAR FROM sale_date)::int AS year,
               COUNT(*) FILTER (WHERE n_rows BETWEEN :low AND :high)::float8
                   / COUNT(*) AS deals_share,
               COALESCE(SUM(sale_price) FILTER (WHERE n_rows BETWEEN :low AND :high), 0)::float8
                   / SUM(sale_price)::float8 AS dollars_share
        FROM deals
        WHERE EXTRACT(MONTH FROM sale_date) <= 9
        GROUP BY 1
        ORDER BY 1
    """
    return read_sql(engine, sql, {"low": low, "high": high})

def bulk_dollars_by_borough(engine: sqlalchemy.Engine, bundle: str = "all") -> pd.DataFrame:
    """Bulk-deal dollars in each borough, Q1 2023 to Q3 2026.

    Each bulk deal counts once at its sale price. `bundle` is "all", "small"
    (2 to 5 properties) or "large" (6 or more). One row per borough with bulk
    deals. Columns: borough_name, bulk_dollars.
    """
    low, high = BUNDLE_SIZES[bundle]
    sql = DEALS_SQL + """
        SELECT b.borough_name, SUM(d.sale_price)::float8 AS bulk_dollars
        FROM deals d
        JOIN borough b ON b.borough_id = d.borough_id
        WHERE d.n_rows BETWEEN :low AND :high
        GROUP BY b.borough_name
        ORDER BY bulk_dollars DESC
    """
    return read_sql(engine, sql, {"low": low, "high": high})


def bulk_dollars_by_category(engine: sqlalchemy.Engine, bundle: str = "all") -> pd.DataFrame:
    """Bulk-deal dollars in each property category, Q1 2023 to Q3 2026.

    Each bulk deal counts once at its sale price, in its category when all its
    properties share one, otherwise in a row called "Mixed". `bundle` is "all",
    "small" or "large". Columns: category_name, bulk_dollars.
    """
    low, high = BUNDLE_SIZES[bundle]
    sql = DEALS_SQL + """
        SELECT COALESCE(c.category_name, 'Mixed') AS category_name,  -- no category = Mixed
               SUM(d.sale_price)::float8 AS bulk_dollars
        FROM deals d
        LEFT JOIN building_class_category c ON c.category_id = d.category_id
        WHERE d.n_rows BETWEEN :low AND :high
        GROUP BY 1
        ORDER BY bulk_dollars DESC
    """
    return read_sql(engine, sql, {"low": low, "high": high})