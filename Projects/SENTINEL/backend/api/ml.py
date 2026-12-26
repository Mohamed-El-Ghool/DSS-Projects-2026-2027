from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from backend.schemas.models import ForecastResponse, ForecastRow, RiskResponse, RiskRow, WeatherName
from backend.services import core
from src.models.predict import Predictor

router = APIRouter()


def _weather(pred: Predictor, name: str) -> dict | None:
    return pred.scenario_weather(name) or None


@router.get("/forecast", response_model=ForecastResponse, tags=["ml"], summary="Daily demand forecast per area")
def forecast(horizon: int = Query(7, ge=1, le=28), area: str | None = None, weather_scenario: WeatherName = "None"):
    pred = core.predictor()
    if area and area not in pred.meta["areas"]:
        raise HTTPException(404, f"unknown area {area}")
    df = pred.forecast(horizon, _weather(pred, weather_scenario))
    if area:
        df = df[df["area_code"] == area]
    tot = df.groupby("date")["forecast"].sum()
    return ForecastResponse(model=pred.meta["forecast"]["selected"], model_version=pred.meta["version"], horizon=horizon,
                            weather_scenario=weather_scenario,
                            interval_note="Interval = empirical 10th-90th percentile of validation residuals; not a calibrated guarantee.",
                            rows=[ForecastRow(date=str(r.date.date()), area_code=r.area_code, borough=r.borough, forecast=float(r.forecast),
                                              lower=float(r.lower), upper=float(r.upper), risk_class=r.risk_class, p_high=float(r.p_high))
                                  for r in df.itertuples()],
                            city_total={str(k.date()): float(v) for k, v in tot.items()})


@router.get("/forecast/backtest", tags=["ml"], summary="Actual vs predicted on the held-out test period")
def backtest(area: str | None = None):
    pred = core.predictor()
    df = pred.test_predictions()
    if area:
        df = df[df["area_code"] == area]
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    return {"kind": "model_prediction_on_historical_test_period", "rows": df.to_dict("records")}


@router.get("/risk/areas", response_model=RiskResponse, tags=["ml"], summary="Demand-risk class per area for a planning day")
def risk_areas(day: int = Query(1, ge=1, le=14), weather_scenario: WeatherName = "None"):
    pred = core.predictor()
    fc = pred.forecast(day, _weather(pred, weather_scenario))
    fc = fc[fc["date"] == fc["date"].max()]
    meta = core.area_meta()
    cl = pred.clusters().set_index("area_code")["cluster_name"].to_dict()
    rows = [RiskRow(area_code=r.area_code, name=meta.loc[r.area_code, "AreaName"], borough=r.borough,
                    latitude=float(meta.loc[r.area_code, "Latitude"]), longitude=float(meta.loc[r.area_code, "Longitude"]),
                    forecast=float(r.forecast), risk_class=r.risk_class, p_low=float(r.p_low), p_normal=float(r.p_normal),
                    p_high=float(r.p_high), cluster=cl.get(r.area_code)) for r in fc.itertuples()]
    return RiskResponse(date=str(fc["date"].iloc[0].date()), rows=rows, thresholds=pred.meta["risk"]["thresholds_relative_demand"])


@router.get("/models/metrics", tags=["ml"], summary="Stored model metadata and evaluation metrics")
def metrics():
    return core.predictor().meta


@router.get("/models/explain", tags=["ml"], summary="Local SHAP explanation for an area's next-day forecast")
def explain(area: str, weather_scenario: WeatherName = "None"):
    pred = core.predictor()
    if area not in pred.meta["areas"]:
        raise HTTPException(404, f"unknown area {area}")
    return pred.explain(area, _weather(pred, weather_scenario))


@router.get("/models/clusters", tags=["ml"], summary="K-Means area clusters")
def clusters():
    pred = core.predictor()
    return {"silhouette": pred.meta["clustering"]["silhouette"], "k": pred.meta["clustering"]["k"],
            "rows": pred.clusters().to_dict("records")}
