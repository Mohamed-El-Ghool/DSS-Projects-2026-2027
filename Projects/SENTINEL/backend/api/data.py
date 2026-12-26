from __future__ import annotations

import json
from datetime import date

from fastapi import APIRouter, HTTPException, Query

from backend.schemas.models import HealthResponse, LocationOut
from backend.services import core, queries
from src.config import DATA_PROCESSED, DATA_RAW
from src.etl import olap
from src.etl.db import read_sql
from src.etl.persist import get_scenario, list_scenarios
from src.models import registry

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["system"], summary="Service health")
def health():
    ready = core.db_ready()
    kind = period = None
    if ready:
        kind = read_sql("SELECT MIN(DataSource) AS k FROM FactHourlyDemand", engine=core.engine())["k"].iloc[0]
        r = read_sql("SELECT MIN(FullDate) AS a, MAX(FullDate) AS b FROM DimDate", engine=core.engine()).iloc[0]
        period = [str(r["a"])[:10], str(r["b"])[:10]]
    return HealthResponse(status="ok" if ready else "database_empty", database_ready=ready,
                          model_version=registry.latest_version(), data_kind=kind, data_period=period)


@router.get("/locations", response_model=list[LocationOut], tags=["data"], summary="Geographical areas")
def locations():
    df = core.locations_df()
    return [LocationOut(area_code=r.AreaCode, name=r.AreaName, borough=r.Borough,
                        population=None if r.Population != r.Population else int(r.Population),
                        pop_density=None if r.PopDensity != r.PopDensity else float(r.PopDensity),
                        latitude=r.Latitude, longitude=r.Longitude, source=r.Source) for r in df.itertuples()]


@router.get("/incidents/summary", tags=["data"], summary="Historical incident summary (SQL on the warehouse)")
def incidents_summary(start: date | None = None, end: date | None = None, borough: str | None = None,
                      area: str | None = None, incident_type: str | None = None):
    if start and end and start > end:
        raise HTTPException(422, "start must be on or before end")
    return queries.incident_summary(core.engine(), start and start.isoformat(), end and end.isoformat(), borough, area, incident_type)


@router.get("/olap/{name}", tags=["data"], summary="Run a named OLAP/SQL query")
def olap_endpoint(name: str, year: int | None = None, borough: str | None = None, area: str | None = None,
                  incident_type: str | None = None, start: date | None = None, end: date | None = None,
                  min_avg_daily: float = Query(100, ge=0)):
    if name not in olap.load_queries():
        raise HTTPException(404, f"unknown query. Available: {sorted(olap.load_queries())}")
    sql = olap.load_queries()[name]
    p = {"year": year, "borough": borough, "area": area, "incident_type": incident_type,
         "start_key": start and int(start.isoformat().replace("-", "")), "end_key": end and int(end.isoformat().replace("-", "")),
         "min_avg_daily": min_avg_daily}
    needed = {k: v for k, v in p.items() if f":{k}" in sql}
    missing = [k for k, v in needed.items() if v is None]
    if missing:
        raise HTTPException(422, f"query '{name}' needs parameters: {missing}")
    return {"query": name, "sql": sql, "rows": queries.olap_query(core.engine(), name, needed)}


@router.get("/data/quality", tags=["data"], summary="Latest data-quality report and source info")
def quality():
    f = DATA_PROCESSED / "data_quality.json"
    if not f.exists():
        raise HTTPException(404, "No data-quality report yet. Run the ETL.")
    src = json.loads((DATA_RAW / "source_info.json").read_text()) if (DATA_RAW / "source_info.json").exists() else {}
    return {"source": src, "report": json.loads(f.read_text())}


@router.get("/scenarios", tags=["scenarios"], summary="Saved scenarios")
def scenarios():
    df = list_scenarios(core.engine())
    df["CreatedAt"] = df["CreatedAt"].astype(str)
    return df.to_dict("records")


@router.get("/scenarios/{key}", tags=["scenarios"], summary="One saved scenario (payoff and allocations)")
def scenario(key: int):
    try:
        return get_scenario(key, core.engine())
    except KeyError:
        raise HTTPException(404, "scenario not found")


@router.get("/audit", tags=["system"], summary="Audit log of analysis runs")
def audit(limit: int = Query(50, ge=1, le=500)):
    df = read_sql("SELECT AuditKey, CreatedAt, Endpoint, ParamsJson, SummaryJson FROM AuditLog ORDER BY AuditKey DESC LIMIT :n", {"n": limit}, core.engine()) \
        if core.engine().dialect.name != "mssql" else \
        read_sql("SELECT TOP (:n) AuditKey, CreatedAt, Endpoint, ParamsJson, SummaryJson FROM AuditLog ORDER BY AuditKey DESC", {"n": limit}, core.engine())
    df["CreatedAt"] = df["CreatedAt"].astype(str)
    return df.to_dict("records")
