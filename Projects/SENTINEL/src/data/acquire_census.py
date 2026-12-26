"""Population (ACS 5-year, B01003_001E) and ZCTA centroids/land area (Census Gazetteer) for the ZIPs in the EMS data.
ACS API: https://api.census.gov/data/2022/acs/acs5   Gazetteer: https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.html
Run after acquire_ems. Output: data/raw/areas.csv (area_code, area_name, borough, population, area_sqkm, lat, lon)
Assumption: NYC ZIP code == Census ZCTA (close, not identical; documented limitation).
"""
from __future__ import annotations

import io
import os
import zipfile

import pandas as pd
import requests

from src.config import DATA_RAW

GAZ = "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2023_Gazetteer/2023_Gaz_zcta_national.zip"
ACS = "https://api.census.gov/data/2022/acs/acs5"


def acquire() -> None:
    hourly = pd.read_csv(DATA_RAW / "hourly_demand.csv", dtype={"area_code": str}, usecols=["area_code", "borough"])
    zips = hourly.drop_duplicates("area_code")
    params = {"get": "B01003_001E", "for": "zip code tabulation area:*"}
    if os.getenv("CENSUS_API_KEY"):
        params["key"] = os.environ["CENSUS_API_KEY"]
    r = requests.get(ACS, params=params, timeout=120)
    r.raise_for_status()
    js = r.json()
    pop = pd.DataFrame(js[1:], columns=js[0]).rename(columns={"B01003_001E": "population", "zip code tabulation area": "area_code"})
    g = requests.get(GAZ, timeout=120)
    g.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(g.content)) as z:
        gaz = pd.read_csv(z.open(z.namelist()[0]), sep="\t", dtype={"GEOID": str})
    gaz.columns = [c.strip() for c in gaz.columns]
    gaz = gaz.rename(columns={"GEOID": "area_code", "ALAND_SQMI": "sqmi", "INTPTLAT": "lat", "INTPTLONG": "lon"})
    gaz["area_sqkm"] = gaz["sqmi"] * 2.58999
    out = zips.merge(pop[["area_code", "population"]], on="area_code", how="left") \
              .merge(gaz[["area_code", "area_sqkm", "lat", "lon"]], on="area_code", how="left")
    out["population"] = pd.to_numeric(out["population"], errors="coerce")
    out["area_name"] = "ZIP " + out["area_code"]
    out[["area_code", "area_name", "borough", "population", "area_sqkm", "lat", "lon"]].to_csv(DATA_RAW / "areas.csv", index=False)
    print(f"areas={len(out)}, missing population={out['population'].isna().sum()}")


if __name__ == "__main__":
    acquire()
