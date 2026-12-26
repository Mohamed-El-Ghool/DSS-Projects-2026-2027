"""Calibrates the three states of nature (S1/S2/S3) from historical citywide daily demand.

ratio(day) = day total / local trend (centered 29-day mean), adjusted so each weekday averages 1.0.
S1 Low: ratio < STATE_LOW_THRESHOLD, S3 High: ratio > STATE_HIGH_THRESHOLD, otherwise S2 Normal.
Probability(state) = share of historical days in that state. Multiplier(state) = mean ratio of those days.
Area volatility (used to make high-demand days hit volatile areas harder) = CV of the area's own detrended ratio,
normalised to mean 1.
"""
from __future__ import annotations

import pandas as pd
from sqlalchemy import text

from src.config import STATE_HIGH_THRESHOLD, STATE_LOW_THRESHOLD, STATES
from src.etl.db import get_engine, read_sql


def day_ratios(series: pd.Series) -> pd.Series:
    base = series.rolling(29, center=True, min_periods=15).mean()
    r = series / base
    return r / r.groupby(r.index.dayofweek).transform("mean")


def calibrate_states(engine=None) -> dict:
    eng = engine or get_engine()
    df = read_sql("SELECT FullDate, AreaCode, IncidentCount FROM vw_daily_demand", engine=eng)
    df["FullDate"] = pd.to_datetime(df["FullDate"])
    city = df.groupby("FullDate")["IncidentCount"].sum().sort_index()
    r = day_ratios(city).dropna()
    state = pd.cut(r, [-1, STATE_LOW_THRESHOLD, STATE_HIGH_THRESHOLD, 99], labels=["S1", "S2", "S3"], right=False)
    out = {}
    for code in STATES:
        sel = r[state == code]
        out[code] = {"probability": float(len(sel) / len(r)), "multiplier": float(sel.mean()) if len(sel) else 1.0,
                     "days": int(len(sel))}
    wide = df.pivot(index="FullDate", columns="AreaCode", values="IncidentCount").sort_index()
    vol = {}
    for a in wide.columns:
        ra = day_ratios(wide[a]).dropna()
        vol[a] = float(ra.std())
    v = pd.Series(vol)
    out["volatility"] = (v / v.mean()).to_dict()
    out["thresholds"] = {"low": STATE_LOW_THRESHOLD, "high": STATE_HIGH_THRESHOLD}
    out["days_total"] = int(len(r))
    return out


def store_states(cal: dict, engine=None) -> None:
    eng = engine or get_engine()
    with eng.begin() as con:
        for i, code in enumerate(STATES):
            con.execute(text("UPDATE DimStateOfNature SET DemandMultiplier=:m, Probability=:p, Description=:d WHERE StateCode=:c"),
                        {"m": cal[code]["multiplier"], "p": cal[code]["probability"],
                         "d": f"{cal[code]['days']} of {cal['days_total']} historical days; ratio thresholds {cal['thresholds']['low']}/{cal['thresholds']['high']}",
                         "c": code})


def load_states(engine=None) -> dict:
    """States as stored in the warehouse + volatility recomputed from history."""
    eng = engine or get_engine()
    dim = read_sql("SELECT StateCode, DemandMultiplier, Probability FROM DimStateOfNature ORDER BY StateKey", engine=eng)
    cal = calibrate_states(eng)
    for _, r in dim.iterrows():
        cal[r["StateCode"]]["multiplier"] = float(r["DemandMultiplier"])
        cal[r["StateCode"]]["probability"] = float(r["Probability"])
    return cal
