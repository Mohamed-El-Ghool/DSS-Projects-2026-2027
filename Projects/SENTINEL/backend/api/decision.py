from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import Response

from backend.schemas.models import DecisionRequest, OptimizeRequest, ScenarioParams, WhatIfRequest
from backend.services import core
from src.decision.analysis import analyze, build_context
from src.decision.whatif import run_whatif
from src.etl.persist import log_audit, save_scenario
from src.optimization.allocator import ILPParams
from src.visualization.report import decision_report

router = APIRouter()


def _run(req: ScenarioParams, ilp: ILPParams | None = None) -> dict:
    pred = core.predictor()
    ctx = build_context(pred, day=req.day, growth_pct=req.growth_pct, weather=req.weather, mode=req.mode,
                        regional=req.regional, engine=core.engine(), area_meta=core.area_meta().assign(borough=lambda d: d["borough"]))
    return analyze(ctx, resources=req.resources, availability_pct=req.availability_pct, probs=req.probs,
                   min_units=req.min_units, hurwicz_alpha=req.hurwicz_alpha, ilp=ilp)


def _summ(res: dict) -> dict:
    if not res.get("ok"):
        return {"ok": False, "error": res.get("error")}
    return {"ok": True, "recommendation": res["recommendation"]["alternative"],
            "criteria": {k: v["alternative"] for k, v in res["criteria"].items()}}


@router.get("/decision/payoff-matrix", tags=["decision"], summary="Payoff and regret matrices for the baseline scenario")
def payoff_matrix(resources: int = 60, growth_pct: float = 0, weather: str = "None", day: int = 1):
    res = _run(ScenarioParams(resources=resources, growth_pct=growth_pct, weather=weather, day=day))
    return {"kind": "simulation", "ok": res["ok"], "error": res.get("error"), "states": res["states"],
            "payoff": res.get("payoff"), "regret": res.get("regret"), "allocations": res.get("allocations"), "inputs": res["inputs"]}


@router.post("/decision/analyze", tags=["decision"], summary="Full decision analysis (alternatives, states, criteria, recommendation)")
def analyze_endpoint(req: DecisionRequest):
    res = _run(req)
    res["kind"] = "simulation"
    if res.get("ok") and req.save_as:
        res["scenario_key"] = save_scenario(res, req.save_as, req.model_dump())
    log_audit("decision/analyze", req.model_dump(), _summ(res), core.engine())
    return res


@router.post("/decision/report", tags=["decision"], summary="PDF decision report", response_class=Response)
def report(req: DecisionRequest):
    res = _run(req)
    if not res.get("ok"):
        return Response(content=res.get("error", "infeasible"), status_code=422)
    log_audit("decision/report", req.model_dump(), _summ(res), core.engine())
    return Response(content=decision_report(res), media_type="application/pdf",
                    headers={"Content-Disposition": "attachment; filename=sentinel_decision_report.pdf"})


@router.post("/allocation/optimize", tags=["optimization"], summary="ILP allocation (A4) compared with A1-A3")
def optimize_endpoint(req: OptimizeRequest):
    ilp = ILPParams(alpha=req.alpha, beta=req.beta, kappa=req.kappa, mu=req.mu, min_units=req.min_units)
    res = _run(req, ilp)
    out = {"kind": "simulation", "ok": res["ok"], "error": res.get("error"), "ilp": res["ilp"], "inputs": res["inputs"],
           "areas": res["areas"]}
    if res["ok"]:
        out.update({"allocations": res["allocations"], "comparison": res["comparison"],
                    "improvement_of_A4_pct": res["improvement_of_A4_pct"], "unserved_by_area": res["unserved_by_area"]})
    log_audit("allocation/optimize", req.model_dump(), {"ok": res["ok"], "status": res["ilp"]["status"]}, core.engine())
    return out


@router.post("/simulation/what-if", tags=["simulation"], summary="Before/after what-if comparison")
def whatif(req: WhatIfRequest):
    pred = core.predictor()
    sc = req.scenario.model_dump()
    out = run_whatif(pred, sc, req.baseline.model_dump(), engine=core.engine())
    out["kind"] = "simulation"
    if req.save_as and out["scenario"].get("ok"):
        out["scenario_key"] = save_scenario(out["scenario"], req.save_as, sc)
    log_audit("simulation/what-if", {"baseline": req.baseline.model_dump(), "scenario": sc},
              {"recommendation_changed": out.get("recommendation_changed"), "scenario": _summ(out["scenario"])}, core.engine())
    return out
