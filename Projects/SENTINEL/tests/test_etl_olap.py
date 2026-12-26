import pandas as pd
import pytest
from sqlalchemy import create_engine

from src.etl import olap
from src.etl.db import read_sql
from src.etl.pipeline import run_etl


def test_etl_builds_consistent_warehouse(tmp_path):
    eng = create_engine(f"sqlite:///{tmp_path / 't.db'}")
    summary = run_etl(eng, log=lambda *_: None)
    assert summary["areas"] == 12 and summary["rows_hourly"] > 0
    orphans = read_sql("""SELECT COUNT(*) AS n FROM FactHourlyDemand f LEFT JOIN DimLocation l ON l.LocationKey=f.LocationKey
                          LEFT JOIN DimDate d ON d.DateKey=f.DateKey WHERE l.LocationKey IS NULL OR d.DateKey IS NULL""", engine=eng)["n"][0]
    assert orphans == 0
    st = read_sql("SELECT Probability, DemandMultiplier FROM DimStateOfNature", engine=eng)
    assert abs(st["Probability"].sum() - 1) < 1e-9 and st["DemandMultiplier"].between(0.5, 1.5).all()
    assert read_sql("SELECT COUNT(*) AS n FROM vw_daily_demand", engine=eng)["n"][0] == 12 * 730


def test_slice_matches_direct_sum(engine):
    s = olap.run("olap_slice_year", {"year": 2023})
    direct = read_sql("SELECT SUM(f.IncidentCount) n FROM FactHourlyDemand f JOIN DimDate d ON d.DateKey=f.DateKey WHERE d.Year=2023")["n"][0]
    assert s["Incidents"].sum() == direct


def test_dice_respects_all_three_filters(engine):
    d = olap.run("olap_dice", {"start_key": 20230301, "end_key": 20230331, "borough": "Bronx", "incident_type": "CARDIAC"})
    assert (d["IncidentTypeName"] == "CARDIAC").all()
    assert d["AreaName"].str.startswith("Bronx").all()
    assert pd.to_datetime(d["FullDate"]).between("2023-03-01", "2023-03-31").all()


def test_rollup_levels_are_consistent(engine):
    daily = olap.run("olap_rollup_daily", {"start_key": 20220101, "end_key": 20231231})["Incidents"].sum()
    monthly = olap.run("olap_rollup_monthly")["Incidents"].sum()
    sub = olap.run("olap_rollup_subtotals")
    grand = sub[sub["Borough"] == "GRAND TOTAL"]["Incidents"].iloc[0]
    assert daily == monthly == grand


def test_drill_down_adds_up(engine):
    city = olap.run("olap_drill_city").set_index("Year")["Incidents"][2023]
    boro = olap.run("olap_drill_borough", {"year": 2023})
    assert boro["Incidents"].sum() == city
    top = boro.iloc[0]["Borough"]
    area = olap.run("olap_drill_area", {"year": 2023, "borough": top})
    assert area["Incidents"].sum() == boro.iloc[0]["Incidents"]
    hour = olap.run("olap_drill_hour", {"year": 2023, "area": area.iloc[0]["AreaName"]})
    assert hour["Incidents"].sum() == area.iloc[0]["Incidents"] and len(hour) == 24


def test_sql_requirements_queries_run(engine):
    assert len(olap.run("sql_select_join")) == 20
    g = olap.run("sql_group_aggregates")
    assert {"TotalIncidents", "AvgPerAreaHour", "MinPerAreaHour", "MaxPerAreaHour"} <= set(g.columns)
    assert not olap.run("sql_having_top_areas", {"min_avg_daily": 0}).empty


def test_unknown_query():
    with pytest.raises(KeyError):
        olap.run("nope")
