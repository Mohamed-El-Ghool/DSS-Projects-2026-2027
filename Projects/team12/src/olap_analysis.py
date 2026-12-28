"""
olap_analysis.py
================
The four OLAP operations on the sales data cube (star schema: fact_sales + dimensions).

Dimensions and their hierarchies
    Time      : year  ->  quarter  ->  month (year_month)
    Location  : region ->  branch            (location_type is a separate attribute of branch)
    Product   : product_category
    Demand    : demand_level
Measures      : revenue, cost_of_goods, operating_cost, rent, net_profit, customers

    Roll-up    : go UP a hierarchy (month -> quarter -> year, branch -> region)  = less detail
    Drill-down : go DOWN a hierarchy (year -> quarter -> month)                  = more detail
    Slice      : fix ONE dimension to ONE value (e.g. year = 2025)
    Dice       : filter SEVERAL dimensions at once (e.g. 2025 + Cairo + Clothing)
"""
from __future__ import annotations

import pandas as pd

MEASURES = ["revenue", "cost_of_goods", "operating_cost", "rent", "net_profit", "customers"]

# hierarchy level -> the columns that identify one member of that level
TIME_LEVELS = {"Year": ["year"], "Quarter": ["year", "quarter"], "Month": ["year", "year_month"]}
GEO_LEVELS = {"Region": ["region"], "Branch": ["region", "branch"]}
DIMENSIONS = {"year": "Year", "quarter": "Quarter", "region": "Region", "branch": "Branch",
              "location_type": "Location type", "product_category": "Product category",
              "demand_level": "Demand level"}


def _aggregate(df: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    out = df.groupby(by, as_index=False)[MEASURES].sum()
    out["net_margin_pct"] = (100 * out["net_profit"] / out["revenue"]).round(2)
    return out


def _clean_time_key(out: pd.DataFrame) -> pd.DataFrame:
    # month level: 'year_month' already contains the year -> keep a single readable column
    if "year_month" in out.columns and "year" in out.columns:
        out = out.drop(columns="year")
    return out


def roll_up(df: pd.DataFrame, level: str, hierarchy: str | None = None) -> pd.DataFrame:
    """Aggregate to a HIGHER level of a hierarchy (time: Month/Quarter/Year, geo: Branch/Region).
    The hierarchy is detected from the level name unless it is given explicitly."""
    if hierarchy is None:
        hierarchy = "time" if level in TIME_LEVELS else "geo"
    levels = TIME_LEVELS if hierarchy == "time" else GEO_LEVELS
    return _clean_time_key(_aggregate(df, levels[level]))


def drill_down(df: pd.DataFrame, level: str, hierarchy: str | None = None, **parent) -> pd.DataFrame:
    """
    Show a LOWER (more detailed) level, optionally inside one parent member, e.g.
    drill_down(df, 'Month', year=2025) -> the 12 months of 2025
    drill_down(df, 'Branch', region='Cairo') -> the branches of Cairo
    """
    for col, val in parent.items():
        if val is not None:
            df = df[df[col] == val]
    return roll_up(df, level, hierarchy)   # same aggregation, but at the detailed level


def slice_cube(df: pd.DataFrame, dimension: str, value) -> pd.DataFrame:
    """SLICE: keep ONE value of ONE dimension (returns the sub-cube, not aggregated)."""
    return df[df[dimension] == value]


def dice_cube(df: pd.DataFrame, filters: dict[str, list]) -> pd.DataFrame:
    """DICE: keep several values of SEVERAL dimensions, e.g. {'year': [2024, 2025], 'region': ['Cairo']}."""
    out = df
    for col, values in filters.items():
        if values:
            out = out[out[col].isin(values)]
    return out


def summarize_cube(sub: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Aggregate a (sliced / diced) sub-cube by the chosen columns."""
    if sub.empty:
        return pd.DataFrame(columns=by + MEASURES + ["net_margin_pct"])
    return _aggregate(sub, by)


def pivot_cube(df: pd.DataFrame, rows: str, cols: str, measure: str = "net_profit") -> pd.DataFrame:
    """Cross-tab (pivot table) of one measure - the classic OLAP 'cube view'."""
    return df.pivot_table(index=rows, columns=cols, values=measure, aggfunc="sum", margins=True,
                          margins_name="Total").round(0)


# SQL equivalents - shown in the app so students can see that OLAP = GROUP BY + WHERE
EQUIVALENT_SQL = {
    "roll-up": "SELECT year, SUM(revenue), SUM(net_profit) FROM v_sales_flat GROUP BY year;   -- month -> year",
    "drill-down": "SELECT year_month, SUM(revenue), SUM(net_profit) FROM v_sales_flat WHERE year = 2025 GROUP BY year_month;",
    "slice": "SELECT * FROM v_sales_flat WHERE year = 2025;        -- ONE dimension fixed",
    "dice": "SELECT * FROM v_sales_flat WHERE year IN (2024, 2025) AND region = 'Cairo' AND product_category = 'Clothing';",
}
