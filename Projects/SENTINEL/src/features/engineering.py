"""Reusable feature pipeline for daily demand per area.

Leakage rules: every lag/rolling feature is computed with shift(1) or more, so a row for day t only uses
information up to day t-1. Calendar features are known in advance. Weather columns are observed weather for
training rows and a forecast/climatology/scenario value at prediction time (documented limitation).
Target is relative demand: y = count / roll28 (28-day mean of days before t).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

from src.etl.db import get_engine, read_sql

FEATURES = ["dow", "month", "doy_sin", "doy_cos", "is_weekend", "is_holiday",
            "lag1_r", "lag7_r", "lag14_r", "roll7_r", "roll28",
            "tmax", "tmin", "prcp", "snow", "pop_density", "area_id"]
RAW_COLS = ["date", "area_code", "count", "tmax", "tmin", "prcp", "snow", "pop_density"]


def load_daily(engine=None) -> pd.DataFrame:
    """Daily demand per area from the warehouse (view vw_daily_demand). Real SQL, no cached CSVs."""
    df = read_sql("""SELECT FullDate, AreaCode, Borough, IncidentCount, HighSeverityCount, AvgResponseSeconds,
                            TmaxC, TminC, PrcpMm, SnowMm, PopDensity
                     FROM vw_daily_demand ORDER BY AreaCode, FullDate""", engine=engine or get_engine())
    df = df.rename(columns={"FullDate": "date", "AreaCode": "area_code", "IncidentCount": "count", "TmaxC": "tmax",
                            "TminC": "tmin", "PrcpMm": "prcp", "SnowMm": "snow", "PopDensity": "pop_density"})
    df["date"] = pd.to_datetime(df["date"])
    for c in ("tmax", "tmin", "prcp", "snow"):
        df[c] = df[c].fillna(df[c].median() if c in ("tmax", "tmin") else 0.0)
    return df


def build_features(df: pd.DataFrame, area_index: dict[str, int]) -> pd.DataFrame:
    d = df[RAW_COLS].copy().sort_values(["area_code", "date"]).reset_index(drop=True)
    g = d.groupby("area_code")["count"]
    d["roll28"] = g.transform(lambda s: s.shift(1).rolling(28, min_periods=14).mean())
    d["roll7"] = g.transform(lambda s: s.shift(1).rolling(7, min_periods=4).mean())
    for lag in (1, 7, 14):
        d[f"lag{lag}"] = g.shift(lag)
    d["lag1_r"], d["lag7_r"], d["lag14_r"] = d["lag1"] / d["roll28"], d["lag7"] / d["roll28"], d["lag14"] / d["roll28"]
    d["roll7_r"] = d["roll7"] / d["roll28"]
    dt = d["date"].dt
    d["dow"], d["month"] = dt.dayofweek, dt.month
    d["doy_sin"], d["doy_cos"] = np.sin(2 * np.pi * dt.dayofyear / 365.25), np.cos(2 * np.pi * dt.dayofyear / 365.25)
    d["is_weekend"] = (d["dow"] >= 5).astype(int)
    hol = USFederalHolidayCalendar().holidays(d["date"].min(), d["date"].max() + pd.Timedelta(days=60))
    d["is_holiday"] = d["date"].isin(hol).astype(int)
    d["area_id"] = d["area_code"].map(area_index)
    d["target_r"] = d["count"] / d["roll28"]
    return d


def chronological_split(dates: pd.Series, train=0.70, val=0.15) -> tuple[pd.Timestamp, pd.Timestamp]:
    u = np.sort(dates.unique())
    return pd.Timestamp(u[int(len(u) * train)]), pd.Timestamp(u[int(len(u) * (train + val))])


def climatology(hist: pd.DataFrame) -> pd.DataFrame:
    """Mean weather per day-of-year (smoothed +-3 days). Used for future days when no forecast/scenario is given."""
    w = hist.drop_duplicates("date")[["date", "tmax", "tmin", "prcp", "snow"]].copy()
    w["doy"] = w["date"].dt.dayofyear
    m = w.groupby("doy")[["tmax", "tmin", "prcp", "snow"]].mean()
    m = m.reindex(range(1, 367)).interpolate(limit_direction="both")
    ext = pd.concat([m.iloc[-3:], m, m.iloc[:3]])
    sm = ext.rolling(7, center=True, min_periods=1).mean().iloc[3:-3]
    sm.index = range(1, 367)
    return sm
