"""Warehouse queries used by the API (all numbers come from SQL on the star schema)."""
from __future__ import annotations

import pandas as pd

from src.etl import olap
from src.etl.db import read_sql


def _where(start: str | None, end: str | None, borough: str | None, area: str | None) -> tuple[str, dict]:
    cond, p = ["1=1"], {}
    if start:
        cond.append("f.DateKey >= :sk")
        p["sk"] = int(start.replace("-", ""))
    if end:
        cond.append("f.DateKey <= :ek")
        p["ek"] = int(end.replace("-", ""))
    if borough:
        cond.append("l.Borough = :b")
        p["b"] = borough
    if area:
        cond.append("l.AreaCode = :a")
        p["a"] = area
    return " AND ".join(cond), p


def incident_summary(engine, start=None, end=None, borough=None, area=None, incident_type=None) -> dict:
    w, p = _where(start, end, borough, area)
    base = "FROM FactHourlyDemand f JOIN DimDate d ON d.DateKey=f.DateKey JOIN DimLocation l ON l.LocationKey=f.LocationKey"
    k = read_sql(f"""SELECT SUM(f.IncidentCount) AS total, SUM(f.HighSeverityCount) AS high, COUNT(DISTINCT l.LocationKey) AS areas,
                     COUNT(DISTINCT f.DateKey) AS days,
                     SUM(f.IncidentCount*COALESCE(f.AverageResponseSeconds,0))*1.0/NULLIF(SUM(f.IncidentCount),0) AS avg_resp {base} WHERE {w}""", p, engine).iloc[0]
    daily = read_sql(f"SELECT d.FullDate AS date, SUM(f.IncidentCount) AS incidents, SUM(f.HighSeverityCount) AS high {base} WHERE {w} GROUP BY d.FullDate ORDER BY d.FullDate", p, engine)
    hourly = read_sql(f"SELECT f.HourOfDay AS hour, SUM(f.IncidentCount) AS incidents {base} WHERE {w} GROUP BY f.HourOfDay ORDER BY f.HourOfDay", p, engine)
    boro = read_sql(f"SELECT l.Borough AS borough, SUM(f.IncidentCount) AS incidents, SUM(f.HighSeverityCount) AS high {base} WHERE {w} GROUP BY l.Borough ORDER BY incidents DESC", p, engine)
    area_t = read_sql(f"SELECT l.AreaCode AS area_code, l.AreaName AS name, l.Borough AS borough, SUM(f.IncidentCount) AS incidents {base} WHERE {w} GROUP BY l.AreaCode, l.AreaName, l.Borough ORDER BY incidents DESC", p, engine)
    # incident type mix from the incident fact (daily grain)
    cond, tp = ["1=1"], {}
    for key, col, val in (("sk", "e.DateKey >= :sk", start and int(start.replace('-', ''))), ("ek", "e.DateKey <= :ek", end and int(end.replace('-', ''))),
                          ("b", "l.Borough = :b", borough), ("a", "l.AreaCode = :a", area), ("t", "t.IncidentTypeName = :t", incident_type)):
        if val:
            cond.append(col)
            tp[key] = val
    types = read_sql(f"""SELECT t.IncidentTypeName AS incident_type, t.Category AS category, SUM(e.IncidentCount) AS incidents
                         FROM FactEmergencyIncident e JOIN DimIncidentType t ON t.IncidentTypeKey=e.IncidentTypeKey
                         JOIN DimLocation l ON l.LocationKey=e.LocationKey WHERE {' AND '.join(cond)}
                         GROUP BY t.IncidentTypeName, t.Category ORDER BY incidents DESC""", tp, engine)
    for df in (daily,):
        df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    return {"kind": "historical_observation",
            "kpis": {"total_incidents": int(k["total"] or 0), "high_severity": int(k["high"] or 0), "areas": int(k["areas"] or 0),
                     "days": int(k["days"] or 0), "avg_response_seconds": None if pd.isna(k["avg_resp"]) else float(k["avg_resp"])},
            "daily": daily.to_dict("records"), "hourly_profile": hourly.to_dict("records"), "by_borough": boro.to_dict("records"),
            "by_area": area_t.to_dict("records"), "by_incident_type": types.to_dict("records")}


def olap_query(engine, name: str, params: dict) -> list[dict]:
    df = olap.run(name, params, engine)
    return [{k: (None if pd.isna(v) else (v.item() if hasattr(v, "item") else str(v) if hasattr(v, "isoformat") else v)) for k, v in r.items()}
            for r in df.to_dict("records")]
