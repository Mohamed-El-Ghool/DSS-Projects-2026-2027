"""Orchestrates the decision science engine: forecast -> state demands -> alternatives -> payoff -> criteria -> advice.
No UI or HTTP imports: usable from notebooks, API and tests."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from src.config import (ALTERNATIVES, BASE_RESOURCES, MIN_UNITS_PER_AREA, STATES, STATIC_BASELINE_DAYS, TARGET_UTILIZATION, UTILITY_WEIGHTS, WEATHER_SCENARIOS)
from src.decision import criteria as C
from src.decision.calibration import load_states
from src.decision.payoff import payoff_matrix, state_demands
from src.decision.strategies import demand_based, equal_allocation, static_allocation
from src.models.predict import Predictor
from src.optimization.allocator import ILPParams, optimize

CRITERIA_LABEL = {"maximin": "Maximin", "maximax": "Maximax", "minimax_regret": "Minimax Regret", "emv": "EMV"}


@dataclass
class Context:
    areas: list[str]
    names: list[str]
    boroughs: list[str]
    demand: np.ndarray          # planning-day expected demand per area (after scenario adjustments)
    baseline_demand: np.ndarray  # before scenario adjustments
    p_high: np.ndarray
    vol: np.ndarray
    cap: float
    static_shares: np.ndarray
    states: dict
    day: str
    mode: str
    notes: list[str]


def _names(pred: Predictor) -> pd.DataFrame:
    return pred.hist.drop_duplicates("area_code")[["area_code", "AreaName", "Borough"]].set_index("area_code") \
        if "AreaName" in pred.hist.columns else None


def build_context(pred: Predictor, day: int = 1, growth_pct: float = 0.0, weather: str = "None", mode: str = "assumption",
                  regional: dict[str, float] | None = None, engine=None, area_meta: pd.DataFrame | None = None) -> Context:
    if weather not in WEATHER_SCENARIOS:
        raise ValueError(f"unknown weather scenario '{weather}'. Options: {list(WEATHER_SCENARIOS)}")
    if mode not in ("assumption", "reforecast"):
        raise ValueError("mode must be 'assumption' or 'reforecast'")
    if not -90 <= growth_pct <= 300:
        raise ValueError("growth_pct must be between -90 and 300")
    areas = pred.meta["areas"]
    base_fc = pred.forecast(day)
    base_fc = base_fc[base_fc["date"] == base_fc["date"].max()].set_index("area_code").loc[areas]
    base = base_fc["forecast"].values.astype(float)
    notes = []
    if weather != "None" and mode == "reforecast":
        fc = pred.forecast(day, weather=pred.scenario_weather(weather))
        fc = fc[fc["date"] == fc["date"].max()].set_index("area_code").loc[areas]
        demand, p_high = fc["forecast"].values.astype(float), fc["p_high"].values.astype(float)
        notes.append(f"Weather scenario '{weather}' re-forecast by the ML model (tmax/tmin/prcp overridden).")
    else:
        mult = WEATHER_SCENARIOS[weather][3] if weather != "None" else 1.0
        demand, p_high = base * mult, base_fc["p_high"].values.astype(float)
        if weather != "None":
            notes.append(f"Weather scenario '{weather}' applied as a fixed assumption multiplier x{mult} to the baseline forecast (no new ML prediction).")
    if growth_pct:
        demand = demand * (1 + growth_pct / 100)
        notes.append(f"Demand growth of {growth_pct:+.0f}% applied to forecast (assumption).")
    if regional:
        bad = [a for a in regional if a not in areas]
        if bad:
            raise ValueError(f"unknown areas in regional adjustments: {bad}")
        demand = demand * np.array([regional.get(a, 1.0) for a in areas])
        notes.append("Regional demand multipliers applied (assumption).")
    if (demand < 0).any():
        raise ValueError("adjusted demand cannot be negative")
    # capacity per unit is calibrated once on the UNMODIFIED baseline and BASE_RESOURCES, then held fixed
    cap = float(base.sum() / (BASE_RESOURCES * TARGET_UTILIZATION))
    first = pred.hist[pred.hist["date"] < pred.hist["date"].min() + pd.Timedelta(days=STATIC_BASELINE_DAYS)]
    shares = first.groupby("area_code")["count"].mean().reindex(areas).values
    cal = load_states(engine)
    vol = np.array([cal["volatility"][a] for a in areas])
    states = {s: {"probability": cal[s]["probability"], "multiplier": cal[s]["multiplier"], "days": cal[s]["days"]} for s in STATES}
    nm = area_meta if area_meta is not None else pred.areas_meta.set_index("area_code")
    names = [str(a) for a in areas]
    if "AreaName" in nm.columns:
        names = [nm.loc[a, "AreaName"] for a in areas]
    boro = [nm.loc[a, "borough"] if "borough" in nm.columns else "" for a in areas]
    day_s = str(base_fc["date"].iloc[0].date()) if "date" in base_fc.columns else ""
    return Context(areas, names, boro, demand, base, p_high, vol, cap, shares, states, day_s, mode, notes)


def _sens(payoff: np.ndarray, p0: np.ndarray) -> dict:
    alts = list(ALTERNATIVES)
    rest = p0[:2] / p0[:2].sum() if p0[:2].sum() > 0 else np.array([.5, .5])
    sweep = []
    for p3 in np.round(np.linspace(0, 1, 21), 2):
        p = np.array([rest[0] * (1 - p3), rest[1] * (1 - p3), p3])
        r = C.emv(payoff, p)
        sweep.append({"p_high": float(p3), "emv": dict(zip(alts, r["scores"])), "winner": alts[r["index"]]})
    switches = [{"between_p_high": [a["p_high"], b["p_high"]], "from": a["winner"], "to": b["winner"]}
                for a, b in zip(sweep, sweep[1:]) if a["winner"] != b["winner"]]
    grid = []
    for p1 in np.round(np.linspace(0, 1, 11), 2):
        for p3 in np.round(np.linspace(0, 1 - p1, int(round((1 - p1) * 10)) + 1), 2):
            p = np.array([p1, max(0.0, 1 - p1 - p3), p3])
            grid.append({"p_low": float(p1), "p_high": float(p3), "winner": alts[C.emv(payoff, p / p.sum())["index"]]})
    return {"sweep": sweep, "switch_points": switches, "grid": grid}


def analyze(ctx: Context, resources: int = BASE_RESOURCES, availability_pct: float = 100.0, probs: dict | None = None,
            min_units: int = MIN_UNITS_PER_AREA, hurwicz_alpha: float = 0.5, ilp: ILPParams | None = None) -> dict:
    if not 0 < availability_pct <= 100:
        raise ValueError("availability_pct must be in (0, 100]")
    if resources < 0:
        raise ValueError("resources must be >= 0")
    R = int(np.floor(resources * availability_pct / 100))
    n = len(ctx.areas)
    st = ctx.states
    mult = {s: st[s]["multiplier"] for s in STATES}
    p = np.array([st[s]["probability"] for s in STATES]) if probs is None else np.array([probs[s] for s in STATES], float)
    p = C.validate_probabilities(p, 3)
    demands = state_demands(ctx.demand, ctx.vol, mult)
    ilp_p = ilp or ILPParams(min_units=min_units)
    ilp_p.min_units = min_units
    expected = sum(p[i] * demands[s] for i, s in enumerate(STATES))
    res = optimize(expected, demands["S3"], ctx.p_high, ctx.vol, ctx.cap, R, ilp_p)
    out: dict = {"ok": res.status == "Optimal", "inputs": {"resources": resources, "availability_pct": availability_pct,
                 "resources_effective": R, "min_units": min_units, "capacity_per_unit": ctx.cap, "mode": ctx.mode,
                 "weights": UTILITY_WEIGHTS, "notes": ctx.notes, "planning_date": ctx.day},
                 "areas": [{"area_code": a, "name": nm, "borough": b, "demand": float(d), "p_high": float(ph), "volatility": float(v)}
                           for a, nm, b, d, ph, v in zip(ctx.areas, ctx.names, ctx.boroughs, ctx.demand, ctx.p_high, ctx.vol)],
                 "states": {s: {"name": STATES[s], "probability": float(p[i]), "multiplier": mult[s],
                                "historical_days": st[s]["days"]} for i, s in enumerate(STATES)},
                 "ilp": {"status": res.status, "message": res.message, "objective": res.objective, **res.detail}}
    if res.status != "Optimal":
        out["error"] = res.message or f"Optimization {res.status}"
        return out
    allocs = {"A1": static_allocation(ctx.static_shares, R), "A2": equal_allocation(n, R),
              "A3": demand_based(ctx.demand, R), "A4": res.allocation}
    pm, detail = payoff_matrix(allocs, demands, ctx.cap)
    M = pm.values
    reg = C.regret_matrix(M)
    alts = list(ALTERNATIVES)
    crit = {"maximin": C.maximin(M), "maximax": C.maximax(M), "minimax_regret": C.minimax_regret(M), "emv": C.emv(M, p)}
    emv_scores = crit["emv"]["scores"]
    for k, v in crit.items():
        if len(v["ties"]) > 1 and k != "emv":      # tie-break: highest EMV among tied alternatives, then row order
            v["index"] = max(v["ties"], key=lambda i: (round(emv_scores[i], 9), -i))
        v["alternative"] = alts[v["index"]]
        v["tied_alternatives"] = [alts[i] for i in v["ties"]]
    extras = {"laplace": C.laplace(M), "hurwicz": C.hurwicz(M, hurwicz_alpha)}
    for k, v in extras.items():
        v["alternative"] = alts[v["index"]]
    out["allocations"] = {a: [int(v) for v in x] for a, x in allocs.items()}
    out["payoff"] = {"alternatives": alts, "states": list(STATES), "matrix": M.tolist()}
    out["regret"] = {"matrix": reg.tolist()}
    out["criteria"] = crit
    out["extra_criteria"] = extras
    out["comparison"] = [{"alternative": a, "name": ALTERNATIVES[a],
                          **{f"unserved_{s}": detail[(a, s)]["unserved"] for s in STATES},
                          **{f"coverage_{s}": detail[(a, s)]["coverage"] for s in STATES},
                          "expected_unserved": float(sum(p[i] * detail[(a, s)]["unserved"] for i, s in enumerate(STATES))),
                          "expected_coverage": float(sum(p[i] * detail[(a, s)]["coverage"] for i, s in enumerate(STATES))),
                          "expected_utilization": float(sum(p[i] * detail[(a, s)]["utilization"] for i, s in enumerate(STATES))),
                          "units": int(allocs[a].sum())} for a in alts]
    base_unserved = {c["alternative"]: c["expected_unserved"] for c in out["comparison"]}
    out["improvement_of_A4_pct"] = {a: (100 * (base_unserved[a] - base_unserved["A4"]) / base_unserved[a] if base_unserved[a] > 0 else 0.0)
                                    for a in ("A1", "A2", "A3")}
    out["unserved_by_area"] = {a: detail[(a, "S2")]["unserved_by_area"] for a in alts}
    out["sensitivity"] = _sens(M, p)
    out.update(_advise(out))
    return out


def _advise(out: dict) -> dict:
    crit, alts = out["criteria"], out["payoff"]["alternatives"]
    M = np.array(out["payoff"]["matrix"])
    reg = np.array(out["regret"]["matrix"])
    votes: dict[str, int] = {}
    for c in crit.values():
        votes[c["alternative"]] = votes.get(c["alternative"], 0) + 1
    top = max(votes.values())
    cands = [a for a, v in votes.items() if v == top]
    rec = crit["emv"]["alternative"] if crit["emv"]["alternative"] in cands else (
        crit["minimax_regret"]["alternative"] if crit["minimax_regret"]["alternative"] in cands else sorted(cands)[0])
    i = alts.index(rec)
    nm = ALTERNATIVES
    sel = {k: crit[k]["alternative"] for k in crit}
    unique = set(sel.values())
    why = []
    if len(unique) == 1:
        why.append(f"All four criteria agree on {rec} ({nm[rec]}), so the recommendation does not depend on attitude to risk.")
    else:
        why.append("The criteria disagree because they answer different questions:")
        why.append(f"Maximin ({sel['maximin']}) protects the worst case: it picks the alternative whose lowest payoff is highest ({crit['maximin']['value']:.1f}).")
        why.append(f"Maximax ({sel['maximax']}) bets on the best case ({crit['maximax']['value']:.1f}) and ignores downside.")
        why.append(f"Minimax Regret ({sel['minimax_regret']}) limits how far we can fall behind the best choice in any state (max regret {crit['minimax_regret']['value']:.1f}).")
        why.append(f"EMV ({sel['emv']}) weights outcomes by how often each demand state occurred historically (expected payoff {crit['emv']['value']:.1f}).")
    why_not = []
    for a in alts:
        if a == rec:
            continue
        j = alts.index(a)
        d = M[i] - M[j]
        parts = ", ".join(f"{s}: {d[k]:+.1f}" for k, s in enumerate(out["payoff"]["states"]))
        why_not.append({"alternative": a, "name": nm[a], "payoff_difference_vs_recommended": parts,
                        "max_regret": float(reg[j].max()), "emv": float(crit["emv"]["scores"][j])})
    text = (f"Recommend {rec} ({nm[rec]}). It is selected by {votes.get(rec, 0)} of 4 required criteria, "
            f"has an expected payoff of {crit['emv']['scores'][i]:.1f}, a worst-case payoff of {M[i].min():.1f} and a maximum regret of {reg[i].max():.1f}. "
            f"This is a simulated decision-support result for academic use, not a dispatch instruction.")
    sw = out["sensitivity"]["switch_points"]
    if sw:
        s0 = sw[0]
        text += f" The EMV winner changes from {s0['from']} to {s0['to']} when P(High demand) is between {s0['between_p_high'][0]:.2f} and {s0['between_p_high'][1]:.2f}."
    else:
        text += " The EMV winner stays the same for every value of P(High demand) from 0 to 1."
    return {"recommendation": {"alternative": rec, "name": nm[rec], "votes": votes, "summary": text},
            "explanation": why, "why_not_others": why_not}
