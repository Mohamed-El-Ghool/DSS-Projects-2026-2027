"""ETL: raw CSV -> staging -> cleaned dimensions -> facts. Idempotent (rebuilds the warehouse)."""
from __future__ import annotations

import json
from datetime import datetime, timezone

import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar
from sqlalchemy import text

from src.config import ALTERNATIVES, DATA_RAW, STATES, DATABASE_DIR
from src.data.quality import check_raw
from src.etl.db import get_engine
from src.etl.tables import metadata

INSERT_CHUNK = 20_000
EMS_CATEGORY = {"CARDIAC": "Cardiac", "BREATHING": "Respiratory", "INJURY": "Trauma", "SICK": "Medical",
                "UNCONSCIOUS": "Neurological", "OTHER": "Other"}


def weather_category(tmax: float, prcp: float, snow: float) -> str:
    if pd.notna(snow) and snow > 1:
        return "Snow"
    if pd.notna(prcp) and prcp >= 5:
        return "Rain"
    if pd.notna(tmax) and tmax >= 30:
        return "Hot"
    if pd.notna(tmax) and tmax <= 0:
        return "Cold"
    return "Mild"


def _load(df: pd.DataFrame, table: str, eng) -> None:
    df.to_sql(table, eng, if_exists="append", index=False, chunksize=INSERT_CHUNK)


def run_etl(engine=None, log=print) -> dict:
    eng = engine or get_engine()
    source_info = json.loads((DATA_RAW / "source_info.json").read_text())
    kind = "SIMULATED" if source_info.get("kind") == "SIMULATED" else "REAL"

    qa = check_raw()
    if not qa["passed"]:
        failed = [c["name"] for c in qa["checks"] if not c["passed"]]
        raise RuntimeError(f"Data-quality gate failed: {failed}. See data/processed/data_quality.json")
    log("quality gate passed")

    metadata.drop_all(eng)
    metadata.create_all(eng)

    h = pd.read_csv(DATA_RAW / "hourly_demand.csv", dtype={"area_code": str})
    d = pd.read_csv(DATA_RAW / "daily_incident_type.csv", dtype={"area_code": str})
    w = pd.read_csv(DATA_RAW / "weather_daily.csv")
    a = pd.read_csv(DATA_RAW / "areas.csv", dtype={"area_code": str})

    # ---- staging
    for df, name in ((h, "StgHourlyDemand"), (d, "StgDailyIncidentType"), (w, "StgWeather"), (a, "StgAreas")):
        _load(df, name, eng)
    log("staging loaded")

    # ---- DimDate
    all_days = pd.date_range(h["hour_ts"].str[:10].min(), h["hour_ts"].str[:10].max(), freq="D")
    hol = set(USFederalHolidayCalendar().holidays(all_days.min(), all_days.max()))
    dd = pd.DataFrame({"FullDate": all_days})
    dd["DateKey"] = dd["FullDate"].dt.strftime("%Y%m%d").astype(int)
    dd["Year"], dd["Quarter"], dd["Month"] = dd["FullDate"].dt.year, dd["FullDate"].dt.quarter, dd["FullDate"].dt.month
    dd["MonthName"] = dd["FullDate"].dt.strftime("%B")
    dd["WeekOfYear"] = dd["FullDate"].dt.isocalendar().week.astype(int)
    dd["DayOfWeek"] = dd["FullDate"].dt.dayofweek + 1
    dd["DayName"] = dd["FullDate"].dt.strftime("%A")
    dd["IsWeekend"] = dd["DayOfWeek"] >= 6
    dd["IsHoliday"] = dd["FullDate"].isin(hol)
    _load(dd[["DateKey", "FullDate", "Year", "Quarter", "Month", "MonthName", "WeekOfYear", "DayOfWeek", "DayName", "IsWeekend", "IsHoliday"]], "DimDate", eng)

    # ---- DimLocation
    loc = a.drop_duplicates("area_code").reset_index(drop=True).copy()
    loc["LocationKey"] = loc.index + 1
    loc["PopDensity"] = loc["population"] / loc["area_sqkm"]
    loc = loc.rename(columns={"area_code": "AreaCode", "area_name": "AreaName", "borough": "Borough", "population": "Population",
                              "area_sqkm": "AreaSqKm", "lat": "Latitude", "lon": "Longitude"})
    loc["Source"] = kind
    loc["Population"] = loc["Population"].round().astype("Int64")
    _load(loc[["LocationKey", "AreaCode", "AreaName", "Borough", "Population", "AreaSqKm", "PopDensity", "Latitude", "Longitude", "Source"]], "DimLocation", eng)
    loc_key = dict(zip(loc["AreaCode"], loc["LocationKey"]))

    # ---- DimWeather
    ww = w.copy()
    ww["DateKey"] = pd.to_datetime(ww["date"]).dt.strftime("%Y%m%d").astype(int)
    ww = ww[ww["DateKey"].isin(dd["DateKey"])].drop_duplicates("DateKey").reset_index(drop=True)
    ww["WeatherKey"] = ww["DateKey"]
    ww["WeatherCategory"] = [weather_category(*r) for r in zip(ww["tmax_c"], ww["prcp_mm"], ww["snow_mm"])]
    ww = ww.rename(columns={"tmax_c": "TmaxC", "tmin_c": "TminC", "prcp_mm": "PrcpMm", "snow_mm": "SnowMm"})
    _load(ww[["WeatherKey", "DateKey", "TmaxC", "TminC", "PrcpMm", "SnowMm", "WeatherCategory"]], "DimWeather", eng)

    # ---- DimIncidentType
    types = sorted(d["incident_type"].dropna().unique())
    it = pd.DataFrame({"IncidentTypeName": types})
    it["IncidentTypeKey"] = it.index + 1
    it["Category"] = it["IncidentTypeName"].map(lambda t: EMS_CATEGORY.get(str(t).upper(), "Other"))
    it["Source"] = "EMS"
    _load(it[["IncidentTypeKey", "IncidentTypeName", "Category", "Source"]], "DimIncidentType", eng)
    type_key = dict(zip(it["IncidentTypeName"], it["IncidentTypeKey"]))

    # ---- small dims
    _load(pd.DataFrame([{"ResourceKey": 1, "ResourceTypeName": "Response unit (simulated)", "CapacityPerUnit": None,
                         "UnitCost": 1.0, "Source": "SIMULATED"}]), "DimResource", eng)
    descr = {"A1": "Frozen plan: demand shares of the first days of history", "A2": "Same number of units in every area",
             "A3": "Units proportional to forecast demand", "A4": "ILP using expected demand, volatility and risk"}
    _load(pd.DataFrame([{"AlternativeKey": i + 1, "AlternativeCode": c, "AlternativeName": n, "Description": descr[c]}
                        for i, (c, n) in enumerate(ALTERNATIVES.items())]), "DimAlternative", eng)
    _load(pd.DataFrame([{"StateKey": i + 1, "StateCode": c, "StateName": n, "DemandMultiplier": None, "Probability": None,
                         "Description": "Calibrated from history (see src/decision/calibration.py)"}
                        for i, (c, n) in enumerate(STATES.items())]), "DimStateOfNature", eng)

    # ---- facts
    hh = h.copy()
    hh["DateKey"] = hh["hour_ts"].str[:4] + hh["hour_ts"].str[5:7] + hh["hour_ts"].str[8:10]
    hh["DateKey"] = hh["DateKey"].astype(int)
    hh["HourOfDay"] = hh["hour_ts"].str[11:13].astype(int)
    hh["LocationKey"] = hh["area_code"].map(loc_key)
    hh = hh.dropna(subset=["LocationKey"])
    hh = hh.merge(ww[["DateKey", "WeatherKey"]], on="DateKey", how="left")
    hh = hh.reset_index(drop=True)
    hh["DemandKey"] = hh.index + 1
    hh["DataSource"] = kind
    hh = hh.rename(columns={"incident_count": "IncidentCount", "high_severity_count": "HighSeverityCount",
                            "avg_response_seconds": "AverageResponseSeconds"})
    hh["LocationKey"] = hh["LocationKey"].astype(int)
    _load(hh[["DemandKey", "DateKey", "HourOfDay", "LocationKey", "WeatherKey", "IncidentCount", "HighSeverityCount", "AverageResponseSeconds", "DataSource"]], "FactHourlyDemand", eng)

    dx = d.copy()
    dx["DateKey"] = pd.to_datetime(dx["date"]).dt.strftime("%Y%m%d").astype(int)
    dx["LocationKey"] = dx["area_code"].map(loc_key)
    dx["IncidentTypeKey"] = dx["incident_type"].map(type_key)
    dx = dx.dropna(subset=["LocationKey", "IncidentTypeKey"]).merge(ww[["DateKey", "WeatherKey"]], on="DateKey", how="left")
    dx = dx.reset_index(drop=True)
    dx["IncidentKey"] = dx.index + 1
    dx = dx.rename(columns={"severity_group": "SeverityCategory", "incident_count": "IncidentCount", "avg_response_seconds": "AverageResponseSeconds"})
    dx[["LocationKey", "IncidentTypeKey"]] = dx[["LocationKey", "IncidentTypeKey"]].astype(int)
    _load(dx[["IncidentKey", "DateKey", "LocationKey", "IncidentTypeKey", "WeatherKey", "SeverityCategory", "IncidentCount", "AverageResponseSeconds"]], "FactEmergencyIncident", eng)
    log("facts loaded")

    # ---- views (portable SQL)
    with eng.begin() as con:
        for stmt in _split_statements((DATABASE_DIR / "views.sql").read_text()):
            con.execute(text(stmt))
    log("views created")

    # ---- calibrate states of nature from history, store in dim
    from src.decision.calibration import calibrate_states, store_states
    store_states(calibrate_states(eng), eng)
    log("states of nature calibrated")

    summary = {"kind": kind, "rows_hourly": len(hh), "rows_incident": len(dx), "areas": len(loc), "days": len(dd),
               "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    (DATA_RAW.parent / "processed" / "etl_summary.json").write_text(json.dumps(summary, indent=2))
    return summary


def _split_statements(sql: str) -> list[str]:
    lines = [ln for ln in sql.splitlines() if not ln.strip().startswith("--")]
    return [s.strip() for s in "\n".join(lines).split(";") if s.strip()]


if __name__ == "__main__":
    print(run_etl())
