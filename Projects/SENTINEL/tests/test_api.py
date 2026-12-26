import pytest
from fastapi.testclient import TestClient

from backend.main import app

c = TestClient(app)
P = "/api/v1"


def test_health():
    r = c.get(f"{P}/health").json()
    assert r["status"] == "ok" and r["data_kind"] == "SIMULATED" and r["model_version"]


def test_docs_available():
    assert c.get("/docs").status_code == 200 and "/api/v1/decision/analyze" in c.get("/openapi.json").json()["paths"]


def test_locations_schema():
    r = c.get(f"{P}/locations").json()
    assert len(r) == 12 and {"area_code", "name", "borough", "latitude"} <= set(r[0])


def test_incident_summary_and_validation():
    r = c.get(f"{P}/incidents/summary?start=2023-01-01&end=2023-01-31&borough=Bronx").json()
    assert r["kind"] == "historical_observation" and r["kpis"]["days"] == 31 and r["kpis"]["areas"] == 3
    assert c.get(f"{P}/incidents/summary?start=2023-02-01&end=2023-01-01").status_code == 422
    assert c.get(f"{P}/incidents/summary?start=garbage").status_code == 422
    assert c.get(f"{P}/incidents/summary?borough=Atlantis").json()["kpis"]["total_incidents"] == 0


def test_forecast_valid_and_invalid():
    r = c.get(f"{P}/forecast?horizon=3&area=SIM-02").json()
    assert r["kind"] == "model_prediction" and len(r["rows"]) == 3 and r["city_total"]
    assert c.get(f"{P}/forecast?horizon=0").status_code == 422
    assert c.get(f"{P}/forecast?horizon=99").status_code == 422
    assert c.get(f"{P}/forecast?area=XYZ").status_code == 404
    assert c.get(f"{P}/forecast?weather_scenario=Tornado").status_code == 422


def test_risk_and_models():
    r = c.get(f"{P}/risk/areas").json()
    assert len(r["rows"]) == 12 and all(x["risk_class"] in ("Low", "Normal", "High") for x in r["rows"])
    assert "forecast" in c.get(f"{P}/models/metrics").json()
    assert c.get(f"{P}/models/explain?area=SIM-01").json()["contributions"]
    assert c.get(f"{P}/models/explain?area=ZZ").status_code == 404
    assert c.get(f"{P}/forecast/backtest").json()["rows"]


def test_payoff_matrix_endpoint():
    r = c.get(f"{P}/decision/payoff-matrix").json()
    assert r["kind"] == "simulation" and len(r["payoff"]["matrix"]) == 4


def test_decision_analyze_valid_and_saved():
    r = c.post(f"{P}/decision/analyze", json={"resources": 45, "growth_pct": 30, "save_as": "pytest scenario"}).json()
    assert r["ok"] and r["recommendation"]["alternative"] in ("A1", "A2", "A3", "A4") and r["scenario_key"]
    s = c.get(f"{P}/scenarios/{r['scenario_key']}").json()
    assert len(s["decision_rows"]) == 12 and len(s["allocation_rows"]) == 48
    assert any(x["ScenarioName"] == "pytest scenario" for x in c.get(f"{P}/scenarios").json())
    assert c.get(f"{P}/scenarios/999999").status_code == 404
    assert any(a["Endpoint"] == "decision/analyze" for a in c.get(f"{P}/audit?limit=5").json())


@pytest.mark.parametrize("body", [{"resources": -1}, {"availability_pct": 0}, {"growth_pct": 1000}, {"weather": "Tornado"},
                                  {"probs": {"S1": .5, "S2": .5, "S3": .5}}, {"probs": {"S1": 1}}, {"regional": {"SIM-01": 9}}, {"day": 0}])
def test_decision_rejects_invalid_input(body):
    assert c.post(f"{P}/decision/analyze", json=body).status_code == 422


def test_unknown_area_in_regional_is_422():
    assert c.post(f"{P}/decision/analyze", json={"regional": {"NOPE": 1.1}}).status_code == 422


def test_infeasible_is_reported_not_crashed():
    r = c.post(f"{P}/decision/analyze", json={"resources": 5}).json()
    assert r["ok"] is False and "minimum" in r["error"]
    assert c.post(f"{P}/decision/report", json={"resources": 5}).status_code == 422


def test_optimize_endpoint():
    r = c.post(f"{P}/allocation/optimize", json={"resources": 60, "kappa": 0.7}).json()
    assert r["ok"] and sum(r["allocations"]["A4"]) <= 60 and r["improvement_of_A4_pct"]["A2"] > 0
    assert c.post(f"{P}/allocation/optimize", json={"kappa": 2}).status_code == 422


def test_what_if_demo_scenario():
    r = c.post(f"{P}/simulation/what-if", json={"scenario": {"resources": 45, "growth_pct": 30}}).json()
    assert r["uses_new_ml_prediction"] is False and "Fixed" in r["prediction_note"]
    assert sum(r["scenario"]["allocations"]["A4"]) <= 45 < sum(r["baseline"]["allocations"]["A4"]) + 1
    assert sum(a["demand"] for a in r["scenario"]["areas"]) > sum(a["demand"] for a in r["baseline"]["areas"]) * 1.29
    r2 = c.post(f"{P}/simulation/what-if", json={"scenario": {"weather": "Heatwave", "mode": "reforecast"}}).json()
    assert r2["uses_new_ml_prediction"] is True


def test_report_pdf():
    r = c.post(f"{P}/decision/report", json={})
    assert r.headers["content-type"] == "application/pdf" and r.content[:4] == b"%PDF"


def test_olap_endpoint():
    r = c.get(f"{P}/olap/olap_slice_year?year=2022").json()
    assert r["rows"] and "WHERE" in r["sql"]
    assert c.get(f"{P}/olap/olap_slice_year").status_code == 422
    assert c.get(f"{P}/olap/not_a_query").status_code == 404
    assert c.get(f"{P}/data/quality").json()["report"]["passed"] is True
