"""Utility function and payoff matrix.

For an allocation x (units per area), state s with area demand D_s and capacity c per unit:
  served_i   = min(D_s,i , c * x_i)
  coverage   = sum(served) / sum(D)                       share of demand that has capacity
  worst_area = min_i served_i / D_s,i                      equity: coverage of the worst-served area
  utilization= sum(served) / (c * sum(x))                  efficiency: how much deployed capacity is used
  U          = 100 * (w_cov*coverage + w_worst*worst_area + w_util*utilization)     (0..100, higher is better)
All three components are unit-free ratios in [0, 1], so no incompatible units are mixed.
Cost is not in U: every alternative deploys the same number of units (documented in docs/assumptions.md)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import UTILITY_WEIGHTS


def evaluate(x: np.ndarray, demand: np.ndarray, cap: float, weights: dict | None = None) -> dict:
    w = weights or UTILITY_WEIGHTS
    x, demand = np.asarray(x, float), np.asarray(demand, float)
    capacity = cap * x
    served = np.minimum(demand, capacity)
    tot_d = demand.sum()
    coverage = served.sum() / tot_d if tot_d > 0 else 1.0
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(demand > 0, served / demand, 1.0)
    worst = float(ratio.min())
    util = served.sum() / capacity.sum() if capacity.sum() > 0 else 0.0
    u = 100 * (w["coverage"] * coverage + w["worst_area"] * worst + w["utilization"] * util)
    return {"utility": float(u), "coverage": float(coverage), "worst_area_coverage": worst, "utilization": float(util),
            "unserved": float((demand - served).sum()), "served": float(served.sum()), "demand": float(tot_d),
            "unserved_by_area": (demand - served).tolist()}


def state_demands(base_demand: np.ndarray, volatility: np.ndarray, multipliers: dict[str, float]) -> dict[str, np.ndarray]:
    """D_s,i = d_i * (1 + (m_s - 1) * vol_i): citywide shock hits volatile areas harder (vol normalised to mean 1)."""
    return {s: base_demand * (1 + (m - 1) * volatility) for s, m in multipliers.items()}


def payoff_matrix(allocs: dict[str, np.ndarray], demands: dict[str, np.ndarray], cap: float,
                  weights: dict | None = None) -> tuple[pd.DataFrame, dict]:
    states = list(demands)
    mat, detail = [], {}
    for alt, x in allocs.items():
        row = []
        for s in states:
            ev = evaluate(x, demands[s], cap, weights)
            row.append(ev["utility"])
            detail[(alt, s)] = ev
        mat.append(row)
    return pd.DataFrame(mat, index=list(allocs), columns=states), detail
