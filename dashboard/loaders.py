"""What the screens load: each data-layer function, cached for ten minutes.

The queries themselves live in dashboard/metrics.py. These wrappers add the
cache (every viewer shares one answer instead of each sending the same query
to the server) and the plain-words labels the screens need.
"""

import pandas as pd
import streamlit as st

from dashboard import db, metrics

BOROUGHS = ["Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"]
ALL_BOROUGHS = "All boroughs"


def _borough(choice: str | None) -> str | None:
    return None if choice in (None, ALL_BOROUGHS) else choice


@st.cache_data(ttl=600)
def quarterly_market(borough: str | None = None) -> pd.DataFrame:
    df = metrics.quarterly_market(db.get_engine(), _borough(borough)).copy()
    df["quarter"] = [quarter_label(d) for d in df["quarter_start"]]
    return df


@st.cache_data(ttl=600)
def jan_sep_market(borough: str | None = None) -> pd.DataFrame:
    return metrics.jan_sep_market(db.get_engine(), _borough(borough))


@st.cache_data(ttl=600)
def neighborhood_change(borough: str | None = None) -> pd.DataFrame:
    return nice_neighborhoods(metrics.neighborhood_change(db.get_engine(), _borough(borough)))


@st.cache_data(ttl=600)
def neighborhood_momentum(borough: str | None = None) -> pd.DataFrame:
    return nice_neighborhoods(metrics.neighborhood_momentum(db.get_engine(), _borough(borough)))


@st.cache_data(ttl=600)
def category_premiums(year: int) -> pd.DataFrame:
    return nice_categories(metrics.category_premiums(db.get_engine(), year))


@st.cache_data(ttl=600)
def category_momentum() -> pd.DataFrame:
    return nice_categories(metrics.category_momentum(db.get_engine()))


@st.cache_data(ttl=600)
def premium_shift() -> pd.DataFrame:
    return nice_categories(metrics.premium_shift(db.get_engine()))


@st.cache_data(ttl=600)
def new_construction_premium() -> pd.DataFrame:
    return nice_categories(metrics.new_construction_premium(db.get_engine()))


@st.cache_data(ttl=600)
def bulk_share_by_quarter(bundle: str = "all") -> pd.DataFrame:
    df = metrics.bulk_share_by_quarter(db.get_engine(), bundle).copy()
    df["quarter"] = [quarter_label(d) for d in df["quarter_start"]]
    return df


@st.cache_data(ttl=600)
def bulk_share_jan_sep(bundle: str = "all") -> pd.DataFrame:
    return metrics.bulk_share_jan_sep(db.get_engine(), bundle)


@st.cache_data(ttl=600)
def bulk_dollars_by_borough(bundle: str = "all") -> pd.DataFrame:
    return metrics.bulk_dollars_by_borough(db.get_engine(), bundle)


@st.cache_data(ttl=600)
def bulk_dollars_by_category(bundle: str = "all") -> pd.DataFrame:
    return nice_categories(metrics.bulk_dollars_by_category(db.get_engine(), bundle))


def quarter_label(start) -> str:
    """A quarter's first day as the words on a chart: 2023-01-01 becomes Q1 2023."""
    date = pd.Timestamp(start)
    return f"Q{(date.month - 1) // 3 + 1} {date.year}"


# The twelve major categories under the names the stakeholder brief and
# design.md use. Any other category gets a plain reading of its database name.
_CATEGORY_NAMES = {
    "07 RENTALS - WALKUP APARTMENTS": "Walkup Rentals",
    "09 COOPS - WALKUP APARTMENTS": "Walkup Co-ops",
    "10 COOPS - ELEVATOR APARTMENTS": "Elevator Co-ops",
    "12 CONDOS - WALKUP APARTMENTS": "Walkup Condos",
    "13 CONDOS - ELEVATOR APARTMENTS": "Elevator Condos",
    "15 CONDOS - 2-10 UNIT RESIDENTIAL": "2\u201310 Unit Condos",
    "17 CONDO COOPS": "Condo Co-ops",
}


def nice_category(name: str) -> str:
    """'22 STORE BUILDINGS' becomes 'Store Buildings': no code, plain words."""
    if name in _CATEGORY_NAMES:
        return _CATEGORY_NAMES[name]
    words = name.split(" ", 1)[1] if name[:2].isdigit() else name
    if " - " in words:
        first, rest = words.split(" - ", 1)
        if rest.endswith(" APARTMENTS"):
            return f"{rest.removesuffix(' APARTMENTS')} {first}".title()
        words = f"{first}: {rest}"
    return words.title()


def nice_categories(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(category_name=[nice_category(n) for n in df["category_name"]])


def nice_neighborhoods(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(neighborhood_name=[str(n).title() for n in df["neighborhood_name"]])
