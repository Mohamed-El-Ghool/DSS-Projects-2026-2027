"""NOAA daily weather for Central Park (GHCND:USW00094728) via the CDO v2 API.
Docs: https://www.ncei.noaa.gov/cdo-web/webservices/v2  | free token: https://www.ncdc.noaa.gov/cdo-web/token
Output: data/raw/weather_daily.csv  (date, tmax_c, tmin_c, prcp_mm, snow_mm)
Limitation: one station for the whole city, so weather varies in time but not across areas.
"""
from __future__ import annotations

import argparse
import os
from datetime import date

import pandas as pd
import requests

from src.config import DATA_RAW

STATION = "GHCND:USW00094728"
URL = "https://www.ncei.noaa.gov/cdo-web/api/v2/data"


def acquire(start: str, end: str) -> None:
    token = os.getenv("NOAA_CDO_TOKEN")
    if not token:
        raise SystemExit("Set NOAA_CDO_TOKEN (free, https://www.ncdc.noaa.gov/cdo-web/token).")
    rows = []
    for year in range(date.fromisoformat(start).year, date.fromisoformat(end).year + 1):
        s, e = max(start, f"{year}-01-01"), min(end, f"{year}-12-31")
        offset = 1
        while True:
            r = requests.get(URL, headers={"token": token}, timeout=120, params={
                "datasetid": "GHCND", "stationid": STATION, "startdate": s, "enddate": e,
                "datatypes": ["TMAX", "TMIN", "PRCP", "SNOW"], "units": "metric", "limit": 1000, "offset": offset})
            r.raise_for_status()
            js = r.json()
            rows += js.get("results", [])
            if offset + 999 >= js.get("metadata", {}).get("resultset", {}).get("count", 0):
                break
            offset += 1000
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    wide = df.pivot_table(index="date", columns="datatype", values="value").reset_index()
    wide = wide.rename(columns={"TMAX": "tmax_c", "TMIN": "tmin_c", "PRCP": "prcp_mm", "SNOW": "snow_mm"})
    for c in ["tmax_c", "tmin_c", "prcp_mm", "snow_mm"]:
        if c not in wide:
            wide[c] = None
    wide[["date", "tmax_c", "tmin_c", "prcp_mm", "snow_mm"]].to_csv(DATA_RAW / "weather_daily.csv", index=False)
    print(f"weather days={len(wide)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2022-01-01")
    ap.add_argument("--end", default="2023-12-31")
    a = ap.parse_args()
    acquire(a.start, a.end)
