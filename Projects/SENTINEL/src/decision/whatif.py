"""What-if simulator: runs a baseline and a modified scenario through the same engine and reports the differences."""
from __future__ import annotations

from src.config import BASE_RESOURCES
from src.decision.analysis import analyze, build_context
from src.models.predict import Predictor


def run_whatif(pred: Predictor, scenario: dict, baseline: dict | None = None, engine=None) -> dict:
    """scenario keys: resources, availability_pct, growth_pct, weather, mode, regional, day, probs, min_units."""
    b = {"resources": BASE_RESOURCES, "availability_pct": 100.0, "growth_pct": 0.0, "weather": "None",
         "mode": "assumption", "regional": None, "day": 1, "probs": None, "min_units": 1}
    b.update(baseline or {})
    s = {**b, **scenario}

    def run(cfg):
        ctx = build_context(pred, day=cfg["day"], growth_pct=cfg["growth_pct"], weather=cfg["weather"], mode=cfg["mode"],
                            regional=cfg["regional"], engine=engine)
        return analyze(ctx, resources=cfg["resources"], availability_pct=cfg["availability_pct"], probs=cfg["probs"],
                       min_units=cfg["min_units"])

    before, after = run(b), run(s)
    out = {"baseline_config": b, "scenario_config": s, "baseline": before, "scenario": after,
           "uses_new_ml_prediction": bool(s["weather"] != "None" and s["mode"] == "reforecast"),
           "prediction_note": ("The ML model re-predicted demand with the scenario weather."
                               if s["weather"] != "None" and s["mode"] == "reforecast" else
                               "Fixed ML prediction; scenario changes are assumptions applied on top of it.")}
    if before["ok"] and after["ok"]:
        diff = []
        for i, a in enumerate(before["areas"]):
            diff.append({"area_code": a["area_code"], "name": a["name"], "demand_before": a["demand"],
                         "demand_after": after["areas"][i]["demand"],
                         **{f"{alt}_before": before["allocations"][alt][i] for alt in ("A3", "A4")},
                         **{f"{alt}_after": after["allocations"][alt][i] for alt in ("A3", "A4")}})
        out["area_diff"] = diff
        out["decision_changes"] = {k: {"before": before["criteria"][k]["alternative"], "after": after["criteria"][k]["alternative"],
                                       "changed": before["criteria"][k]["alternative"] != after["criteria"][k]["alternative"]}
                                   for k in before["criteria"]}
        out["recommendation_changed"] = before["recommendation"]["alternative"] != after["recommendation"]["alternative"]
        cb = {c["alternative"]: c for c in before["comparison"]}
        ca = {c["alternative"]: c for c in after["comparison"]}
        out["kpi_change"] = {a: {"expected_unserved_before": cb[a]["expected_unserved"], "expected_unserved_after": ca[a]["expected_unserved"],
                                 "expected_coverage_before": cb[a]["expected_coverage"], "expected_coverage_after": ca[a]["expected_coverage"]}
                             for a in cb}
    return out
