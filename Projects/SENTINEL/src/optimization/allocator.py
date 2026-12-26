"""Integer Linear Programming allocation (PuLP + CBC).

x_i  integer units in area i, min_i <= x_i <= max_i, sum x_i <= R
u_i  >= 0 unserved planning demand   u_i >= Dplan_i - cap * x_i
t    >= u_i / Dplan_i                 (largest unserved share = equity term)

minimise  sum_i w_i * u_i  +  mu * (sum_i Dplan_i) * t  +  lambda * sum_i x_i
  w_i    = 1 + alpha * p_high_i + beta * vol_i      risk weight (classifier probability + historical volatility)
  Dplan  = expected demand + kappa * (high-state demand - expected demand)     risk buffer
  lambda = tiny unit cost so unneeded units stay unassigned
Coefficients are parameters (defaults below) and are documented in docs/assumptions.md. Travel time is NOT modelled."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pulp


@dataclass
class ILPParams:
    alpha: float = 1.0      # weight of classifier P(high)
    beta: float = 0.5       # weight of historical volatility
    kappa: float = 0.5      # risk buffer toward the high-demand state
    mu: float = 0.5         # equity (max unserved share) weight
    unit_cost: float = 0.01
    min_units: int = 1
    max_units: int | None = None


@dataclass
class ILPResult:
    status: str
    allocation: np.ndarray | None
    objective: float | None
    message: str = ""
    planning_demand: np.ndarray | None = None
    weights: np.ndarray | None = None
    detail: dict = field(default_factory=dict)


def optimize(expected: np.ndarray, high: np.ndarray, p_high: np.ndarray, vol: np.ndarray, cap: float,
             resources: int, params: ILPParams | None = None) -> ILPResult:
    p = params or ILPParams()
    n = len(expected)
    if resources < 0 or cap <= 0:
        raise ValueError("resources must be >= 0 and capacity > 0")
    if resources < p.min_units * n:
        return ILPResult("Infeasible", None, None,
                         f"{resources} units cannot give each of the {n} areas the minimum of {p.min_units}.")
    plan = expected + p.kappa * np.clip(high - expected, 0, None)
    w = 1 + p.alpha * np.asarray(p_high) + p.beta * np.asarray(vol)
    mx = p.max_units if p.max_units is not None else resources

    m = pulp.LpProblem("sentinel_allocation", pulp.LpMinimize)
    x = [pulp.LpVariable(f"x{i}", lowBound=p.min_units, upBound=mx, cat="Integer") for i in range(n)]
    u = [pulp.LpVariable(f"u{i}", lowBound=0) for i in range(n)]
    t = pulp.LpVariable("t", lowBound=0)
    m += pulp.lpSum(w[i] * u[i] for i in range(n)) + p.mu * float(plan.sum()) * t + p.unit_cost * cap * pulp.lpSum(x)
    m += pulp.lpSum(x) <= resources
    for i in range(n):
        m += u[i] >= float(plan[i]) - cap * x[i]
        m += t * float(plan[i]) >= u[i]
    status = m.solve(pulp.PULP_CBC_CMD(msg=False))
    name = pulp.LpStatus[status]
    if name != "Optimal":
        return ILPResult(name, None, None, f"Solver status: {name}")
    alloc = np.array([int(round(v.value())) for v in x])
    return ILPResult("Optimal", alloc, float(pulp.value(m.objective)), "", plan, w,
                     {"max_unserved_share": float(t.value()), "units_used": int(alloc.sum()), "units_available": resources})
