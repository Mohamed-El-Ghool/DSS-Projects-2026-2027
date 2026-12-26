import shutil

import pandas as pd

from src.config import DATA_RAW
from src.data import quality
from src.etl.db import read_sql
from src.etl.pipeline import weather_category


def test_quality_passes_on_built_data():
    assert quality.check_raw()["passed"]


def test_quality_detects_problems(tmp_path, monkeypatch):
    for f in ("hourly_demand.csv", "daily_incident_type.csv", "weather_daily.csv", "areas.csv"):
        shutil.copy(DATA_RAW / f, tmp_path / f)
    h = pd.read_csv(tmp_path / "hourly_demand.csv")
    h = pd.concat([h, h.iloc[[0]]])                      # duplicate record
    h.loc[h.index[1], "hour_ts"] = "not-a-date"           # invalid timestamp
    h.loc[h.index[2], "area_code"] = "ZZZ"               # unmapped geography
    h.to_csv(tmp_path / "hourly_demand.csv", index=False)
    a = pd.read_csv(tmp_path / "areas.csv")
    a.loc[0, "lat"] = 10.0                                # outside NYC
    a.to_csv(tmp_path / "areas.csv", index=False)
    monkeypatch.setattr(quality, "DATA_RAW", tmp_path)
    monkeypatch.setattr(quality, "DATA_PROCESSED", tmp_path)
    rep = quality.check_raw()
    failed = {c["name"] for c in rep["checks"] if not c["passed"]}
    assert not rep["passed"]
    assert {"Invalid hourly timestamps", "Duplicate hourly keys (hour, area)", "Area mapping (hourly -> areas)",
            "Coordinates inside NYC bounding box"} <= failed


def test_missing_values_handled_in_warehouse(engine):
    n = read_sql("SELECT COUNT(*) AS n FROM FactHourlyDemand WHERE IncidentCount IS NULL OR DateKey IS NULL OR LocationKey IS NULL", engine=engine)["n"][0]
    assert n == 0


def test_aggregation_correctness(engine):
    raw = pd.read_csv(DATA_RAW / "hourly_demand.csv")["incident_count"].sum()
    wh = read_sql("SELECT SUM(IncidentCount) AS n FROM FactHourlyDemand", engine=engine)["n"][0]
    daily_view = read_sql("SELECT SUM(IncidentCount) AS n FROM vw_daily_demand", engine=engine)["n"][0]
    by_type = read_sql("SELECT SUM(IncidentCount) AS n FROM FactEmergencyIncident", engine=engine)["n"][0]
    assert raw == wh == daily_view == by_type


def test_weather_category():
    assert weather_category(35, 0, 0) == "Hot"
    assert weather_category(-5, 0, 0) == "Cold"
    assert weather_category(10, 12, 0) == "Rain"
    assert weather_category(-2, 5, 8) == "Snow"
    assert weather_category(15, 0, 0) == "Mild"


def test_simulator_is_deterministic():
    from src.data.simulate import simulate
    import hashlib
    h1 = hashlib.md5((DATA_RAW / "hourly_demand.csv").read_bytes()).hexdigest()
    simulate()
    h2 = hashlib.md5((DATA_RAW / "hourly_demand.csv").read_bytes()).hexdigest()
    assert h1 == h2


def test_source_labelled():
    assert read_sql("SELECT DISTINCT DataSource AS s FROM FactHourlyDemand")["s"].tolist() == ["SIMULATED"]
