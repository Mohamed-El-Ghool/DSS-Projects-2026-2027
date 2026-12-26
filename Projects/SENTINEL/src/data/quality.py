"""Data-quality checks on the raw CSVs. Results are saved to data/processed/data_quality.json and shown in the UI."""
from __future__ import annotations

import json

import pandas as pd

from src.config import DATA_PROCESSED, DATA_RAW


def check_raw() -> dict:
    rep: dict = {"checks": []}

    def add(name: str, passed: bool, detail: str) -> None:
        rep["checks"].append({"name": name, "passed": bool(passed), "detail": detail})

    h = pd.read_csv(DATA_RAW / "hourly_demand.csv", dtype={"area_code": str})
    d = pd.read_csv(DATA_RAW / "daily_incident_type.csv", dtype={"area_code": str})
    w = pd.read_csv(DATA_RAW / "weather_daily.csv")
    a = pd.read_csv(DATA_RAW / "areas.csv", dtype={"area_code": str})

    ts = pd.to_datetime(h["hour_ts"], errors="coerce")
    add("Invalid hourly timestamps", ts.isna().sum() == 0, f"{int(ts.isna().sum())} unparseable of {len(h):,}")
    dd = pd.to_datetime(d["date"], errors="coerce")
    add("Invalid daily dates", dd.isna().sum() == 0, f"{int(dd.isna().sum())} unparseable of {len(d):,}")
    dup = int(h.duplicated(["hour_ts", "area_code"]).sum())
    add("Duplicate hourly keys (hour, area)", dup == 0, f"{dup} duplicates")
    dupd = int(d.duplicated(["date", "area_code", "incident_type", "severity_group"]).sum())
    add("Duplicate daily keys", dupd == 0, f"{dupd} duplicates")
    neg = int((h["incident_count"] < 0).sum())
    add("Negative counts", neg == 0, f"{neg} rows")
    add("High severity <= total", bool((h["high_severity_count"] <= h["incident_count"]).all()), "high_severity_count <= incident_count")
    miss_resp = h["avg_response_seconds"].isna().mean()
    add("Missing response time", miss_resp < 0.30, f"{miss_resp:.1%} of hourly rows (expected where count = 0 / invalid records)")
    unmapped = sorted(set(h["area_code"]) - set(a["area_code"]))
    add("Area mapping (hourly -> areas)", not unmapped, f"{len(unmapped)} area codes without metadata {unmapped[:5]}")
    bad_geo = a[(a["lat"].isna()) | (a["lon"].isna()) | (~a["lat"].between(40.4, 41.0)) | (~a["lon"].between(-74.3, -73.6))]
    add("Coordinates inside NYC bounding box", len(bad_geo) == 0, f"{len(bad_geo)} areas outside/missing")
    miss_pop = int(a["population"].isna().sum())
    add("Population available", miss_pop == 0, f"{miss_pop} areas missing population")
    days_h = set(ts.dropna().dt.strftime("%Y-%m-%d"))
    miss_w = sorted(days_h - set(w["date"]))
    add("Weather coverage of demand days", len(miss_w) == 0, f"{len(miss_w)} days without weather")
    tot_h, tot_d = int(h["incident_count"].sum()), int(d["incident_count"].sum())
    diff = abs(tot_h - tot_d) / max(tot_h, 1)
    add("Aggregation: hourly total vs daily-by-type total", diff < 0.005, f"hourly={tot_h:,} daily={tot_d:,} diff={diff:.3%}")
    expected = len(set(h["area_code"])) * 24 * len(days_h)
    cov = len(h) / expected
    add("Hourly grid completeness", cov > 0.95, f"{cov:.1%} of expected (area x hour) cells present")
    rep["rows"] = {"hourly": len(h), "daily_by_type": len(d), "weather_days": len(w), "areas": len(a)}
    rep["period"] = [str(ts.min()), str(ts.max())]
    rep["passed"] = all(c["passed"] for c in rep["checks"])
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    (DATA_PROCESSED / "data_quality.json").write_text(json.dumps(rep, indent=2))
    return rep


if __name__ == "__main__":
    r = check_raw()
    for c in r["checks"]:
        print("PASS" if c["passed"] else "FAIL", c["name"], "-", c["detail"])
