"""Writes decision runs to FactResourceAllocation / FactDecisionAnalysis and every API analysis to AuditLog."""
from __future__ import annotations

import json
from datetime import datetime, timezone

import numpy as np
from sqlalchemy import text

from src.etl.db import get_engine, read_sql


def log_audit(endpoint: str, params: dict, summary: dict, engine=None) -> None:
    eng = engine or get_engine()
    with eng.begin() as con:
        con.execute(text("INSERT INTO AuditLog (CreatedAt, Endpoint, ParamsJson, SummaryJson) VALUES (:t,:e,:p,:s)"),
                    {"t": datetime.now(timezone.utc).replace(tzinfo=None), "e": endpoint,
                     "p": json.dumps(params, default=str)[:4000], "s": json.dumps(summary, default=str)[:4000]})


def save_scenario(result: dict, name: str, config: dict, engine=None) -> int:
    eng = engine or get_engine()
    alts = result["payoff"]["alternatives"]
    states = result["payoff"]["states"]
    M = np.array(result["payoff"]["matrix"])
    R = np.array(result["regret"]["matrix"])
    keys = {r.AlternativeCode: r.AlternativeKey for r in read_sql("SELECT AlternativeKey, AlternativeCode FROM DimAlternative", engine=eng).itertuples()}
    skeys = {r.StateCode: r.StateKey for r in read_sql("SELECT StateKey, StateCode FROM DimStateOfNature", engine=eng).itertuples()}
    locs = {r.AreaCode: r.LocationKey for r in read_sql("SELECT LocationKey, AreaCode FROM DimLocation", engine=eng).itertuples()}
    rec = result["recommendation"]["alternative"]
    with eng.begin() as con:
        con.execute(text("""INSERT INTO DimScenario (ScenarioName, CreatedAt, TotalResources, DemandGrowthPct, WeatherScenario, Mode, Notes)
                            VALUES (:n,:t,:r,:g,:w,:m,:x)"""),
                    {"n": name[:120], "t": datetime.now(timezone.utc).replace(tzinfo=None), "r": int(config.get("resources", 0)),
                     "g": float(config.get("growth_pct", 0)), "w": config.get("weather", "None"), "m": config.get("mode", "assumption"),
                     "x": json.dumps(result["inputs"].get("notes", []))})
        sk = con.execute(text("SELECT MAX(ScenarioKey) FROM DimScenario")).scalar()
        crit_by_alt: dict[str, list[str]] = {}
        for c, v in result["criteria"].items():
            crit_by_alt.setdefault(v["alternative"], []).append(c)
        for i, a in enumerate(alts):
            for j, s in enumerate(states):
                con.execute(text("""INSERT INTO FactDecisionAnalysis (ScenarioKey, AlternativeKey, StateKey, PayoffValue, RegretValue, DecisionCriterion, SelectedAlternative)
                                    VALUES (:sk,:a,:s,:p,:r,:c,:sel)"""),
                            {"sk": sk, "a": keys[a], "s": skeys[s], "p": float(M[i, j]), "r": float(R[i, j]),
                             "c": ";".join(crit_by_alt.get(a, [])) or None, "sel": a == rec})
        area_rows = {x["area_code"]: x for x in result["areas"]}
        for a in alts:
            emv = result["criteria"]["emv"]["scores"][alts.index(a)]
            for k, code in enumerate(area_rows):
                con.execute(text("""INSERT INTO FactResourceAllocation (ScenarioKey, LocationKey, AlternativeKey, ResourceKey, AssignedResourceCount,
                                    PredictedDemand, UnservedDemand, AllocationCost, UtilityScore) VALUES (:sk,:l,:a,1,:n,:d,:u,:c,:ut)"""),
                            {"sk": sk, "l": locs[code], "a": keys[a], "n": int(result["allocations"][a][k]),
                             "d": float(area_rows[code]["demand"]), "u": float(result["unserved_by_area"][a][k]),
                             "c": float(result["allocations"][a][k]), "ut": float(emv)})
    return int(sk)


def list_scenarios(engine=None):
    return read_sql("""SELECT s.ScenarioKey, s.ScenarioName, s.CreatedAt, s.TotalResources, s.DemandGrowthPct, s.WeatherScenario, s.Mode,
                              MAX(CASE WHEN f.SelectedAlternative = 1 THEN a.AlternativeCode END) AS Recommended
                       FROM DimScenario s
                       LEFT JOIN FactDecisionAnalysis f ON f.ScenarioKey = s.ScenarioKey
                       LEFT JOIN DimAlternative a ON a.AlternativeKey = f.AlternativeKey
                       GROUP BY s.ScenarioKey, s.ScenarioName, s.CreatedAt, s.TotalResources, s.DemandGrowthPct, s.WeatherScenario, s.Mode
                       ORDER BY s.ScenarioKey DESC""", engine=engine)


def get_scenario(key: int, engine=None) -> dict:
    eng = engine or get_engine()
    p = read_sql("""SELECT a.AlternativeCode, st.StateCode, f.PayoffValue, f.RegretValue, f.DecisionCriterion, f.SelectedAlternative
                    FROM FactDecisionAnalysis f JOIN DimAlternative a ON a.AlternativeKey=f.AlternativeKey
                    JOIN DimStateOfNature st ON st.StateKey=f.StateKey WHERE f.ScenarioKey=:k ORDER BY a.AlternativeKey, st.StateKey""", {"k": key}, eng)
    if p.empty:
        raise KeyError(key)
    al = read_sql("""SELECT a.AlternativeCode, l.AreaCode, l.AreaName, r.AssignedResourceCount, r.PredictedDemand, r.UnservedDemand
                     FROM FactResourceAllocation r JOIN DimAlternative a ON a.AlternativeKey=r.AlternativeKey
                     JOIN DimLocation l ON l.LocationKey=r.LocationKey WHERE r.ScenarioKey=:k""", {"k": key}, eng)
    p = p.astype(object).where(p.notna(), None)
    return {"scenario_key": key, "decision_rows": p.to_dict("records"), "allocation_rows": al.to_dict("records")}
