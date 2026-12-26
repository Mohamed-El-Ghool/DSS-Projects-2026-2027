"""Inference: recursive multi-day forecast, risk probabilities, local SHAP explanation, area clusters."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import MODELS_DIR, WEATHER_SCENARIOS
from src.features.engineering import FEATURES, build_features, climatology, load_daily
from src.models import registry


class Predictor:
    def __init__(self, engine=None, version: str | None = None):
        self.arts = registry.load_artefacts(version)
        self.meta = self.arts["metadata"]
        self.area_index = {a: i for i, a in enumerate(self.meta["areas"])}
        self.hist = load_daily(engine)
        self.clim = climatology(self.hist)
        self.last_date = self.hist["date"].max()
        self.areas_meta = (self.hist.drop_duplicates("area_code")[["area_code", "Borough", "pop_density"]]
                           .rename(columns={"Borough": "borough"}))

    # ---- weather helpers
    def weather_for(self, date: pd.Timestamp, override: dict | None) -> dict:
        c = self.clim.loc[min(date.dayofyear, 366)]
        w = {"tmax": float(c["tmax"]), "tmin": float(c["tmin"]), "prcp": float(c["prcp"]), "snow": float(c["snow"])}
        for k, v in (override or {}).items():
            if v is not None:
                w[k] = float(v)
        return w

    @staticmethod
    def scenario_weather(name: str) -> dict:
        t = WEATHER_SCENARIOS[name]
        return {"tmax": t[0], "tmin": t[1], "prcp": t[2], "snow": 0.0 if name == "Snowstorm" else None} if name != "None" else {}

    def forecast(self, horizon: int = 7, weather: dict | None = None) -> pd.DataFrame:
        """Recursive daily forecast per area. `weather` overrides tmax/tmin/prcp/snow for ALL future days."""
        if not 1 <= horizon <= 28:
            raise ValueError("horizon must be between 1 and 28 days")
        cut = self.last_date - pd.Timedelta(days=60)
        frame = self.hist[self.hist["date"] > cut][["date", "area_code", "count", "tmax", "tmin", "prcp", "snow", "pop_density"]].copy()
        out = []
        q = self.meta["forecast"]["interval_relative_residual"]
        for step in range(1, horizon + 1):
            d = self.last_date + pd.Timedelta(days=step)
            w = self.weather_for(d, weather)
            new = pd.DataFrame({"date": d, "area_code": self.meta["areas"], "count": np.nan, **w})
            new["pop_density"] = new["area_code"].map(self.areas_meta.set_index("area_code")["pop_density"])
            frame = pd.concat([frame, new], ignore_index=True)
            feats = build_features(frame, self.area_index)
            row = feats[feats["date"] == d].reset_index(drop=True)
            ratio = self.arts["regressor"].predict(row[FEATURES])
            pred = np.clip(ratio * row["roll28"].values, 0, None)
            proba = self.arts["classifier"].predict_proba(row[FEATURES])
            idx = frame.index[(frame["date"] == d)]
            order = frame.loc[idx, "area_code"].tolist()
            pmap = dict(zip(row["area_code"], pred))
            frame.loc[idx, "count"] = [pmap[a] for a in order]
            res = pd.DataFrame({"date": d, "area_code": row["area_code"], "forecast": pred,
                                "lower": pred / (1 - q["q10"]), "upper": pred / (1 - q["q90"]),
                                "p_low": proba[:, 0], "p_normal": proba[:, 1], "p_high": proba[:, 2],
                                "baseline_28d": row["roll28"].values, "tmax": w["tmax"], "prcp": w["prcp"]})
            out.append(res)
        df = pd.concat(out, ignore_index=True)
        df["risk_class"] = df[["p_low", "p_normal", "p_high"]].values.argmax(axis=1)
        df["risk_class"] = df["risk_class"].map({0: "Low", 1: "Normal", 2: "High"})
        df = df.merge(self.areas_meta[["area_code", "borough"]], on="area_code", how="left")
        return df

    def explain(self, area_code: str, weather: dict | None = None, top: int = 10) -> dict:
        """Local SHAP explanation of the next-day forecast for one area (units: relative demand vs 28-day baseline)."""
        import shap
        if area_code not in self.area_index:
            raise KeyError(area_code)
        cut = self.last_date - pd.Timedelta(days=60)
        frame = self.hist[self.hist["date"] > cut][["date", "area_code", "count", "tmax", "tmin", "prcp", "snow", "pop_density"]].copy()
        d = self.last_date + pd.Timedelta(days=1)
        w = self.weather_for(d, weather)
        new = pd.DataFrame({"date": d, "area_code": self.meta["areas"], "count": np.nan, **w})
        new["pop_density"] = new["area_code"].map(self.areas_meta.set_index("area_code")["pop_density"])
        feats = build_features(pd.concat([frame, new], ignore_index=True), self.area_index)
        row = feats[(feats["date"] == d) & (feats["area_code"] == area_code)]
        ex = shap.TreeExplainer(self.arts["shap_regressor"])
        sv = ex.shap_values(row[FEATURES])[0]
        base = float(np.ravel(ex.expected_value)[0])
        items = sorted(({"feature": f, "value": float(row[f].iloc[0]), "shap": float(s)} for f, s in zip(FEATURES, sv)),
                       key=lambda x: -abs(x["shap"]))[:top]
        return {"area_code": area_code, "date": str(d.date()), "base_value": base,
                "prediction_ratio": base + float(sv.sum()), "baseline_28d": float(row["roll28"].iloc[0]),
                "contributions": items,
                "note": "SHAP values describe how the model reached this number. They are not causal effects."}

    def clusters(self) -> pd.DataFrame:
        v = self.arts["metadata"]["version"]
        return pd.read_csv(MODELS_DIR / v / "area_clusters.csv", dtype={"area_code": str})

    def test_predictions(self) -> pd.DataFrame:
        v = self.arts["metadata"]["version"]
        df = pd.read_csv(MODELS_DIR / v / "test_predictions.csv", dtype={"area_code": str}, parse_dates=["date"])
        return df
