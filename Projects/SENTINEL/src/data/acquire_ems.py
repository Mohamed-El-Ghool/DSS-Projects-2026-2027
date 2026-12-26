"""Download aggregated NYC EMS dispatch data (real data) via SoQL server-side aggregation.

Dataset: "EMS Incident Dispatch Data" on NYC Open Data (Socrata id 76xm-jjuj).
Landing page: https://data.cityofnewyork.us/Public-Safety/EMS-Incident-Dispatch-Data/76xm-jjuj

Nothing is downloaded at row level: the server aggregates, so only small CSVs come back.

IMPORTANT: column names below are my recollection of the schema and MUST be verified.
`python run.py schema` dumps the live schema to docs/ems_schema_dump.json and
`validate_schema` fails loudly if a required column is missing. If NYC renamed anything,
edit COLUMNS below; nothing else needs to change.

Outputs (canonical raw files, consumed by the ETL):
  data/raw/hourly_demand.csv       hour_ts, area_code, borough, incident_count, high_severity_count, avg_response_seconds
  data/raw/daily_incident_type.csv date, area_code, borough, incident_type, severity_group, incident_count, avg_response_seconds
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date

import pandas as pd
import requests

from src.config import DATA_RAW, HIGH_SEVERITY_MAX_LEVEL, ROOT

DATASET_ID = "76xm-jjuj"
BASE = "https://data.cityofnewyork.us"
COLUMNS = {
    "ts": "incident_datetime",
    "call_type": "initial_call_type",
    "severity": "initial_severity_level_code",
    "response": "incident_response_seconds_qy",
    "valid_response": "valid_incident_rspns_time_indc",
    "borough": "borough",
    "zip": "zipcode",
}
PAGE = 50_000


def _headers() -> dict:
    tok = os.getenv("SOCRATA_APP_TOKEN")
    return {"X-App-Token": tok} if tok else {}


def fetch_metadata() -> dict:
    r = requests.get(f"{BASE}/api/views/{DATASET_ID}.json", headers=_headers(), timeout=60)
    r.raise_for_status()
    return r.json()


def validate_schema(meta: dict) -> list[str]:
    present = {c["fieldName"] for c in meta.get("columns", [])}
    return [c for c in COLUMNS.values() if c not in present]


def dump_schema() -> None:
    meta = fetch_metadata()
    out = ROOT / "docs" / "ems_schema_dump.json"
    cols = [{"fieldName": c["fieldName"], "type": c.get("dataTypeName"), "name": c.get("name")}
            for c in meta["columns"]]
    out.write_text(json.dumps({"downloaded": str(date.today()), "rowsUpdatedAt": meta.get("rowsUpdatedAt"),
                               "columns": cols}, indent=2))
    missing = validate_schema(meta)
    print(f"Schema dumped to {out}. {len(cols)} columns.")
    if missing:
        print("MISSING expected columns:", missing, file=sys.stderr)
        sys.exit(1)
    print("All expected columns present.")


def _query(select: str, where: str, group: str, order: str) -> pd.DataFrame:
    frames, offset = [], 0
    while True:
        params = {"$select": select, "$where": where, "$group": group, "$order": order,
                  "$limit": PAGE, "$offset": offset}
        r = requests.get(f"{BASE}/resource/{DATASET_ID}.csv", params=params, headers=_headers(), timeout=300)
        r.raise_for_status()
        from io import StringIO
        df = pd.read_csv(StringIO(r.text), dtype=str)
        if df.empty:
            break
        frames.append(df)
        if len(df) < PAGE:
            break
        offset += PAGE
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def acquire(start: str, end: str) -> None:
    meta = fetch_metadata()
    missing = validate_schema(meta)
    if missing:
        raise SystemExit(f"Schema check failed, missing columns: {missing}. Update COLUMNS.")
    c = COLUMNS
    where = (f"{c['ts']} >= '{start}T00:00:00' AND {c['ts']} < '{end}T00:00:00' "
             f"AND {c['zip']} IS NOT NULL AND {c['borough']} IS NOT NULL")
    sev_hi = f"case({c['severity']} <= {HIGH_SEVERITY_MAX_LEVEL}, 1, true, 0)"
    resp = f"case({c['valid_response']}='Y', {c['response']}, true, null)"

    # hourly by zip: demand + high-severity count + avg response (valid records only)
    hourly = _query(
        select=(f"date_trunc_ymd({c['ts']}) as d, date_extract_hh({c['ts']}) as h, {c['zip']} as area_code, "
                f"{c['borough']} as borough, count(*) as incident_count, sum({sev_hi}) as high_severity_count, "
                f"avg({resp}) as avg_response_seconds"),
        where=where, group="d, h, area_code, borough", order="d, h")
    hourly["hour_ts"] = pd.to_datetime(hourly["d"]).dt.strftime("%Y-%m-%d") + " " + hourly["h"].astype(int).astype(str).str.zfill(2) + ":00:00"
    hourly = hourly[["hour_ts", "area_code", "borough", "incident_count", "high_severity_count", "avg_response_seconds"]]
    hourly.to_csv(DATA_RAW / "hourly_demand.csv", index=False)

    daily = _query(
        select=(f"date_trunc_ymd({c['ts']}) as date, {c['zip']} as area_code, {c['borough']} as borough, "
                f"{c['call_type']} as incident_type, {c['severity']} as sev, count(*) as incident_count, "
                f"avg({resp}) as avg_response_seconds"),
        where=where, group="date, area_code, borough, incident_type, sev", order="date")
    daily["severity_group"] = pd.to_numeric(daily["sev"], errors="coerce").le(HIGH_SEVERITY_MAX_LEVEL).map({True: "HIGH", False: "STANDARD"})
    daily["date"] = pd.to_datetime(daily["date"]).dt.strftime("%Y-%m-%d")
    daily = daily.drop(columns="sev")
    daily.to_csv(DATA_RAW / "daily_incident_type.csv", index=False)

    (DATA_RAW / "source_info.json").write_text(json.dumps({
        "source": "NYC EMS Incident Dispatch Data", "url": f"{BASE}/d/{DATASET_ID}",
        "downloaded": str(date.today()), "period": [start, end], "kind": "REAL"}, indent=2))
    print(f"hourly rows={len(hourly):,} daily rows={len(daily):,}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--schema", action="store_true", help="dump and validate the live schema, then exit")
    ap.add_argument("--start", default="2022-01-01")
    ap.add_argument("--end", default="2024-01-01")
    a = ap.parse_args()
    dump_schema() if a.schema else acquire(a.start, a.end)
