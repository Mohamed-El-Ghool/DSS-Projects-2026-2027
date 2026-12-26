import json

import numpy as np
import pandas as pd
import pytest

from src.features.engineering import FEATURES, build_features, chronological_split, load_daily
from src.models import registry
from src.models.train import metrics, risk_labels, train_all, wape


@pytest.fixture(scope="module")
def daily(engine):
    return load_daily(engine)


def test_wape_mae_rmse_manual():
    y, p = np.array([10.0, 20.0]), np.array([12.0, 15.0])
    m = metrics(y, p)
    assert m["MAE"] == pytest.approx(3.5) and m["RMSE"] == pytest.approx(np.sqrt((4 + 25) / 2)) and wape(y, p) == pytest.approx(7 / 30)


def test_features_do_not_leak_the_target(daily):
    idx = {a: i for i, a in enumerate(sorted(daily["area_code"].unique()))}
    f1 = build_features(daily, idx)
    d2 = daily.copy()
    area, day = d2["area_code"].iloc[400], d2["date"].iloc[400]
    d2.loc[(d2["area_code"] == area) & (d2["date"] == day), "count"] *= 10    # change today's value
    f2 = build_features(d2, idx)
    row1 = f1[(f1["area_code"] == area) & (f1["date"] == day)][FEATURES].iloc[0]
    row2 = f2[(f2["area_code"] == area) & (f2["date"] == day)][FEATURES].iloc[0]
    pd.testing.assert_series_equal(row1, row2)                                 # features for day t ignore count at t


def test_features_use_only_past(daily):
    idx = {a: i for i, a in enumerate(sorted(daily["area_code"].unique()))}
    f = build_features(daily, idx)
    a = f[f["area_code"] == "SIM-01"].reset_index(drop=True)
    i = 50
    assert a.loc[i, "lag1_r"] * a.loc[i, "roll28"] == pytest.approx(a.loc[i - 1, "count"])
    assert a.loc[i, "lag7_r"] * a.loc[i, "roll28"] == pytest.approx(a.loc[i - 7, "count"])
    assert a.loc[i, "roll28"] == pytest.approx(a.loc[i - 28:i - 1, "count"].mean())


def test_chronological_split_is_ordered(daily):
    t_end, v_end = chronological_split(daily["date"])
    assert daily["date"].min() < t_end < v_end < daily["date"].max()


def test_risk_labels():
    r = risk_labels(pd.Series([0.5, 1.0, 1.5]), 0.8, 1.2)
    assert r.tolist() == [0, 1, 2]


def test_saved_models_metadata_and_serialization():
    arts = registry.load_artefacts()
    meta = arts["metadata"]
    assert {"regressor", "classifier", "kmeans", "shap_regressor"} <= set(arts)
    assert meta["features"] == FEATURES and meta["version"] == registry.latest_version()
    sp = meta["split"]
    assert sp["train"][1] < sp["validation"][0] <= sp["validation"][1] < sp["test"][0]       # chronological
    assert meta["forecast"]["test_metrics"]["Seasonal naive (t-7)"]["WAPE"] > 0
    json.dumps(meta)


def test_forecast_beats_seasonal_naive_baseline():
    m = registry.load_artefacts()["metadata"]["forecast"]
    best = m["selected"]
    assert m["test_metrics"][best]["WAPE"] < m["test_metrics"]["Seasonal naive (t-7)"]["WAPE"]


def test_forecast_output(predictor):
    f = predictor.forecast(5)
    assert len(f) == 5 * 12 and (f["forecast"] > 0).all()
    assert (f["lower"] <= f["forecast"]).all() and (f["forecast"] <= f["upper"]).all()
    assert np.allclose(f[["p_low", "p_normal", "p_high"]].sum(axis=1), 1)
    assert f["date"].min() == predictor.last_date + pd.Timedelta(days=1)
    assert set(f["risk_class"]) <= {"Low", "Normal", "High"}


def test_forecast_horizon_validation(predictor):
    for bad in (0, 29):
        with pytest.raises(ValueError):
            predictor.forecast(bad)


def test_weather_override_changes_prediction(predictor):
    base = predictor.forecast(1)["forecast"].sum()
    hot = predictor.forecast(1, {"tmax": 36.0, "tmin": 28.0, "prcp": 0.0})["forecast"].sum()
    assert base != hot


def test_explanation_sums_to_prediction(predictor):
    e = predictor.explain("SIM-03", top=17)
    assert e["prediction_ratio"] == pytest.approx(e["base_value"] + sum(c["shap"] for c in e["contributions"]), abs=1e-4)
    with pytest.raises(KeyError):
        predictor.explain("NOPE")


def test_training_pipeline_runs_and_saves(tmp_path, monkeypatch, engine):
    monkeypatch.setattr(registry, "MODELS_DIR", tmp_path)
    meta = train_all(engine, log=lambda *_: None)
    assert (tmp_path / meta["version"] / "metadata.json").exists()
    assert (tmp_path / "LATEST").read_text() == meta["version"]
    assert 0 <= meta["risk"]["test"][meta["risk"]["selected"]]["high_recall"] <= 1
    assert -1 <= meta["clustering"]["silhouette"] <= 1
