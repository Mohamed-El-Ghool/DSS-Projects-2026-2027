"""Training pipeline: forecasting (baseline, RF, XGBoost), risk classification (RF, XGBoost), clustering (K-Means).
Chronological split. All metrics are computed on the held-out test period by models fit on the training period only.
The deployed models are refit on all available history with the same hyperparameters (stated in metadata)."""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import (classification_report, confusion_matrix, mean_absolute_error, mean_squared_error,
                             silhouette_score)
from sklearn.preprocessing import StandardScaler
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier, XGBRegressor

from src.config import DEMO_SEED
from src.features.engineering import FEATURES, build_features, chronological_split, load_daily
from src.models import registry

warnings.filterwarnings("ignore")
LABELS = ["Low", "Normal", "High"]
RISK_Q = (0.20, 0.80)


def wape(y, p) -> float:
    return float(np.abs(y - p).sum() / np.abs(y).sum())


def metrics(y, p) -> dict:
    return {"MAE": float(mean_absolute_error(y, p)), "RMSE": float(np.sqrt(mean_squared_error(y, p))), "WAPE": wape(np.asarray(y), np.asarray(p))}


def risk_labels(ratio: pd.Series, lo: float, hi: float) -> pd.Series:
    return pd.cut(ratio, [-np.inf, lo, hi, np.inf], labels=[0, 1, 2], right=True).astype(float)


def _xgb_reg(n=500):
    return XGBRegressor(n_estimators=n, learning_rate=0.04, max_depth=4, subsample=0.9, colsample_bytree=0.9,
                        min_child_weight=5, random_state=DEMO_SEED, n_jobs=2, early_stopping_rounds=40 if n else None)


def train_all(engine=None, log=print) -> dict:
    daily = load_daily(engine)
    areas = sorted(daily["area_code"].unique())
    area_index = {a: i for i, a in enumerate(areas)}
    feat = build_features(daily, area_index)
    feat = feat.dropna(subset=FEATURES + ["target_r"]).reset_index(drop=True)
    t_end, v_end = chronological_split(feat["date"])
    tr, va, te = feat[feat["date"] < t_end], feat[(feat["date"] >= t_end) & (feat["date"] < v_end)], feat[feat["date"] >= v_end]
    log(f"train {tr['date'].min().date()}..{tr['date'].max().date()} ({len(tr)}), val {len(va)}, test {te['date'].min().date()}..{te['date'].max().date()} ({len(te)})")

    # ---------- forecasting
    results: dict[str, dict] = {}
    preds: dict[str, np.ndarray] = {}
    y_te = te["count"].values
    preds["Seasonal naive (t-7)"] = te["lag7_r"].values * te["roll28"].values
    rf = RandomForestRegressor(n_estimators=300, min_samples_leaf=3, max_features=0.7, n_jobs=-1, random_state=DEMO_SEED)
    rf.fit(tr[FEATURES], tr["target_r"])
    preds["Random Forest"] = rf.predict(te[FEATURES]) * te["roll28"].values
    xgb = _xgb_reg()
    xgb.fit(tr[FEATURES], tr["target_r"], eval_set=[(va[FEATURES], va["target_r"])], verbose=False)
    preds["XGBoost"] = xgb.predict(te[FEATURES]) * te["roll28"].values
    for k, p in preds.items():
        results[k] = metrics(y_te, p)
    val_pred = {"Random Forest": rf.predict(va[FEATURES]) * va["roll28"].values,
                "XGBoost": xgb.predict(va[FEATURES]) * va["roll28"].values,
                "Seasonal naive (t-7)": va["lag7_r"].values * va["roll28"].values}
    val_wape = {k: wape(va["count"].values, v) for k, v in val_pred.items()}
    best = min(("Random Forest", "XGBoost"), key=lambda k: val_wape[k])  # baseline is a reference, not a candidate
    log(f"validation WAPE {val_wape} -> best={best}")
    resid = va["count"].values - val_pred[best]
    rel = resid / va["count"].values
    interval = {"q10": float(np.quantile(rel, 0.10)), "q90": float(np.quantile(rel, 0.90))}

    test_out = te[["date", "area_code", "count"]].copy()
    for k, p in preds.items():
        test_out[k] = p

    # ---------- risk classification
    base_ratio = tr["target_r"]
    lo, hi = float(base_ratio.quantile(RISK_Q[0])), float(base_ratio.quantile(RISK_Q[1]))
    y_tr_c, y_te_c = risk_labels(tr["target_r"], lo, hi).astype(int), risk_labels(te["target_r"], lo, hi).astype(int)
    rfc = RandomForestClassifier(n_estimators=300, min_samples_leaf=3, class_weight="balanced", n_jobs=-1, random_state=DEMO_SEED)
    rfc.fit(tr[FEATURES], y_tr_c)
    xgc = XGBClassifier(n_estimators=300, learning_rate=0.05, max_depth=4, subsample=0.9, colsample_bytree=0.9, random_state=DEMO_SEED,
                        n_jobs=2, objective="multi:softprob", num_class=3)
    xgc.fit(tr[FEATURES], y_tr_c, sample_weight=compute_sample_weight("balanced", y_tr_c))
    clf_res, clf_models = {}, {"Random Forest": rfc, "XGBoost": xgc}
    for k, m in clf_models.items():
        p = m.predict(te[FEATURES])
        rep = classification_report(y_te_c, p, labels=[0, 1, 2], target_names=LABELS, output_dict=True, zero_division=0)
        clf_res[k] = {"report": rep, "confusion_matrix": confusion_matrix(y_te_c, p, labels=[0, 1, 2]).tolist(),
                      "high_recall": rep["High"]["recall"], "macro_f1": rep["macro avg"]["f1-score"]}
    best_clf = max(clf_res, key=lambda k: (clf_res[k]["high_recall"] + clf_res[k]["macro_f1"]))

    # ---------- clustering (areas)
    tr_daily = daily[daily["date"] < t_end]
    g = tr_daily.groupby("area_code")
    af = pd.DataFrame({"avg_daily": g["count"].mean(), "peak_daily_p95": g["count"].quantile(0.95),
                       "cv": g["count"].std() / g["count"].mean(), "avg_response_s": g["AvgResponseSeconds"].mean(),
                       "high_share": g["HighSeverityCount"].sum() / g["count"].sum()})
    X = StandardScaler().fit_transform(af)
    sil = {}
    for k in range(2, min(6, len(af))):
        sil[k] = float(silhouette_score(X, KMeans(k, n_init=20, random_state=DEMO_SEED).fit_predict(X)))
    k_best = max(sil, key=sil.get)
    km = KMeans(k_best, n_init=20, random_state=DEMO_SEED).fit(X)
    af["cluster"] = km.labels_
    order = af.groupby("cluster")["avg_daily"].mean().sort_values().index.tolist()
    af["cluster_name"] = af["cluster"].map({c: f"Cluster {i + 1}" for i, c in enumerate(order)})

    # ---------- explainability (SHAP on XGBoost regressor; sample of test rows)
    shap_info = None
    try:
        import shap
        sample = te[FEATURES].sample(min(400, len(te)), random_state=DEMO_SEED)
        sv = shap.TreeExplainer(xgb).shap_values(sample)
        shap_info = {"mean_abs": dict(zip(FEATURES, np.abs(sv).mean(axis=0).tolist()))}
    except Exception as exc:  # shap optional
        log(f"SHAP skipped: {exc}")

    fi = dict(zip(FEATURES, (xgb.feature_importances_).tolist()))

    # ---------- deployed models: refit on all history (same hyperparameters)
    allr = pd.concat([tr, va, te])
    n_best = int(getattr(xgb, "best_iteration", 400) + 1)
    if best == "XGBoost":
        dep_reg = XGBRegressor(n_estimators=n_best, learning_rate=0.04, max_depth=4, subsample=0.9, colsample_bytree=0.9,
                               min_child_weight=5, random_state=DEMO_SEED, n_jobs=2)
        dep_reg.fit(allr[FEATURES], allr["target_r"])
    else:
        dep_reg = RandomForestRegressor(n_estimators=300, min_samples_leaf=3, max_features=0.7, n_jobs=-1, random_state=DEMO_SEED)
        dep_reg.fit(allr[FEATURES], allr["target_r"])
    # SHAP model stays an XGB regressor (explains XGBoost behaviour even if RF was selected)
    dep_xgb = XGBRegressor(n_estimators=n_best, learning_rate=0.04, max_depth=4, subsample=0.9, colsample_bytree=0.9,
                           min_child_weight=5, random_state=DEMO_SEED, n_jobs=2).fit(allr[FEATURES], allr["target_r"])
    all_c = risk_labels(allr["target_r"], lo, hi).astype(int)
    dep_clf = clone_fit(clf_models[best_clf], allr[FEATURES], all_c)

    version = registry.new_version()
    meta = {
        "version": version, "data_kind": None, "areas": areas, "features": FEATURES,
        "split": {"train": [str(tr["date"].min().date()), str(tr["date"].max().date())],
                  "validation": [str(va["date"].min().date()), str(va["date"].max().date())],
                  "test": [str(te["date"].min().date()), str(te["date"].max().date())],
                  "rows": {"train": len(tr), "validation": len(va), "test": len(te)}},
        "forecast": {"target": "count / 28-day trailing mean (relative demand), converted back to incident counts",
                     "test_metrics": results, "validation_wape": val_wape, "selected": best, "interval_relative_residual": interval,
                     "deployed_refit_on": [str(allr["date"].min().date()), str(allr["date"].max().date())]},
        "risk": {"labels": LABELS, "thresholds_relative_demand": {"low": lo, "high": hi, "quantiles": RISK_Q,
                 "definition": "label from count/roll28 using TRAIN-period 20th/80th percentiles"},
                 "test": clf_res, "selected": best_clf},
        "clustering": {"k": k_best, "silhouette_by_k": sil, "silhouette": sil[k_best], "features": list(af.columns[:-2])},
        "feature_importance_xgb_gain": fi, "shap_global": shap_info,
        "limitations": [
            "Trained on SIMULATED data unless real data was loaded; metrics do not describe real NYC performance." ,
            "Weather for future days is climatology or a scenario value, not a weather forecast.",
            "Feature importance and SHAP describe model behaviour, not causes.",
            "Daily grain per area; intra-day timing is not forecast."],
        "hyperparameters": {"rf": {"n_estimators": 300, "min_samples_leaf": 3, "max_features": 0.7},
                            "xgb": {"n_estimators": n_best, "learning_rate": 0.04, "max_depth": 4}},
        "seed": DEMO_SEED,
    }
    try:
        from src.etl.db import read_sql
        meta["data_kind"] = read_sql("SELECT MIN(DataSource) AS k FROM FactHourlyDemand", engine=engine)["k"].iloc[0]
    except Exception:
        pass
    if meta["data_kind"] == "SIMULATED":
        meta["limitations"][0] = "Trained on SIMULATED data: metrics describe the pipeline, not real NYC emergency demand."
    else:
        meta["limitations"].pop(0)
    registry.save(version, {"regressor": dep_reg, "shap_regressor": dep_xgb, "classifier": dep_clf, "kmeans": km},
                  meta)
    test_out.to_csv(registry.MODELS_DIR / version / "test_predictions.csv", index=False)
    af.reset_index().to_csv(registry.MODELS_DIR / version / "area_clusters.csv", index=False)
    log(f"saved {version}: forecast selected={best}, WAPE(test)={results[best]['WAPE']:.3f} vs baseline {results['Seasonal naive (t-7)']['WAPE']:.3f}")
    return meta


def clone_fit(model, X, y):
    from sklearn.base import clone
    m = clone(model)
    if isinstance(m, XGBClassifier):
        return m.fit(X, y, sample_weight=compute_sample_weight("balanced", y))
    return m.fit(X, y)


if __name__ == "__main__":
    train_all()
