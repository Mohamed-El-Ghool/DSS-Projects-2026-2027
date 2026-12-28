"""
decision_model.py
=================
Decision-making under uncertainty. Everything is CALCULATED here (nothing is hard-coded),
so when the payoff table or the probabilities change, every result changes too.

Payoff of alternative i under state of nature j (planning horizon = H years):

    payoff(i, j) = H * ( Revenue_ij - COGS_ij - OperatingCost_ij - Rent_ij ) - InitialInvestment_i

Criteria
    Maximin        : choose max_i [ min_j payoff(i, j) ]            (pessimist)
    Maximax        : choose max_i [ max_j payoff(i, j) ]            (optimist)
    Minimax Regret : regret(i, j) = max_k payoff(k, j) - payoff(i, j);
                     choose min_i [ max_j regret(i, j) ]            (avoid big "I wish I had chosen...")
    EMV            : EMV(i) = sum_j P(j) * payoff(i, j);  choose max_i EMV(i)   (expected value)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

STATE_ORDER = ["Low Demand", "Medium Demand", "High Demand"]
TOL = 1e-9


# ---------------------------------------------------------------- payoff matrix
def build_payoff_matrix(scenarios: pd.DataFrame, alternatives: pd.DataFrame,
                        revenue_adj: float = 0.0, cost_adj: float = 0.0,
                        investment_adj: float = 0.0) -> pd.DataFrame:
    """
    Net profit over the planning horizon (EGP). Rows = alternatives, columns = states of nature.
    revenue_adj / cost_adj / investment_adj are fractions (0.10 = +10 %) used for "what-if" analysis.
    Costs = COGS + operating cost + rent (all scaled by cost_adj).
    """
    s = scenarios.merge(alternatives[["alt_id", "initial_investment", "horizon_years"]], on="alt_id")
    s["revenue"] = s["est_annual_revenue"] * (1 + revenue_adj)
    s["costs"] = (s["est_annual_cogs"] + s["est_annual_operating_cost"] + s["est_annual_rent"]) * (1 + cost_adj)
    s["investment"] = s["initial_investment"] * (1 + investment_adj)
    s["payoff"] = s["horizon_years"] * (s["revenue"] - s["costs"]) - s["investment"]
    pm = s.pivot(index="alt_name", columns="state_name", values="payoff")
    order = alternatives.sort_values("alt_id")["alt_name"].tolist()
    return pm.loc[order, [c for c in STATE_ORDER if c in pm.columns]]


def payoff_breakdown(scenarios: pd.DataFrame, alternatives: pd.DataFrame) -> pd.DataFrame:
    """Every component of the payoff formula (to explain the calculation step by step)."""
    s = scenarios.merge(alternatives[["alt_id", "initial_investment", "horizon_years"]], on="alt_id")
    s["annual_net_profit"] = (s["est_annual_revenue"] - s["est_annual_cogs"]
                              - s["est_annual_operating_cost"] - s["est_annual_rent"])
    s["payoff"] = s["horizon_years"] * s["annual_net_profit"] - s["initial_investment"]
    return s[["alt_name", "state_name", "est_annual_customers", "est_annual_revenue", "est_annual_cogs",
              "est_annual_operating_cost", "est_annual_rent", "annual_net_profit", "horizon_years",
              "initial_investment", "payoff"]]


# ---------------------------------------------------------------- probabilities
def validate_probabilities(probs: dict[str, float] | pd.Series, tol: float = 1e-6) -> pd.Series:
    p = pd.Series(probs, dtype=float)
    if (p < -tol).any() or (p > 1 + tol).any():
        raise ValueError("Every probability must be between 0 and 1.")
    if abs(p.sum() - 1.0) > tol:
        raise ValueError(f"Probabilities must sum to 1 (current sum = {p.sum():.6f}).")
    return p


# ---------------------------------------------------------------- criteria
def _winners(series: pd.Series) -> list[str]:
    best = series.max()
    return [i for i, v in series.items() if abs(v - best) <= TOL]


def maximin(payoff: pd.DataFrame) -> dict:
    worst = payoff.min(axis=1).rename("Minimum payoff")
    return {"table": worst, "best": _winners(worst), "value": float(worst.max())}


def maximax(payoff: pd.DataFrame) -> dict:
    best_case = payoff.max(axis=1).rename("Maximum payoff")
    return {"table": best_case, "best": _winners(best_case), "value": float(best_case.max())}


def regret_matrix(payoff: pd.DataFrame) -> pd.DataFrame:
    """regret(i, j) = best payoff in column j  -  payoff(i, j)   (always >= 0)."""
    return payoff.rsub(payoff.max(axis=0), axis=1)


def minimax_regret(payoff: pd.DataFrame) -> dict:
    reg = regret_matrix(payoff)
    max_reg = reg.max(axis=1).rename("Maximum regret")
    low = max_reg.min()
    return {"regret": reg, "table": max_reg, "best": [i for i, v in max_reg.items() if abs(v - low) <= TOL],
            "value": float(low)}


def emv(payoff: pd.DataFrame, probs) -> dict:
    p = validate_probabilities(probs).reindex(payoff.columns)
    if p.isna().any():
        raise ValueError("Probabilities must be given for every state of nature.")
    values = (payoff * p).sum(axis=1).rename("EMV")
    contributions = payoff * p                       # payoff x probability (shown step by step)
    return {"table": values, "contributions": contributions, "best": _winners(values),
            "value": float(values.max()), "probabilities": p}


def analyze(payoff: pd.DataFrame, probs) -> dict:
    """Run the four criteria and return everything needed by the dashboard and the report."""
    results = {"payoff": payoff, "Maximin": maximin(payoff), "Maximax": maximax(payoff),
               "Minimax Regret": minimax_regret(payoff), "EMV": emv(payoff, probs)}
    results["summary"] = summarize(results)
    return results


def summarize(results: dict) -> pd.DataFrame:
    rows = []
    for crit, rule in [("Maximin", "max of the row minimums"), ("Maximax", "max of the row maximums"),
                       ("Minimax Regret", "min of the row maximum regrets"), ("EMV", "max expected value")]:
        r = results[crit]
        rows.append({"Criterion": crit, "Decision rule": rule,
                     "Recommended alternative": " / ".join(r["best"]), "Criterion value (EGP)": r["value"]})
    return pd.DataFrame(rows)


def final_recommendation(results: dict) -> dict:
    """
    Final recommendation = the alternative recommended by the largest number of criteria;
    ties are broken by the EMV criterion (the only criterion that uses probabilities).
    """
    votes: dict[str, int] = {}
    for crit in ["Maximin", "Maximax", "Minimax Regret", "EMV"]:
        for alt in results[crit]["best"]:
            votes[alt] = votes.get(alt, 0) + 1
    top = max(votes.values())
    leaders = [a for a, v in votes.items() if v == top]
    emv_tbl = results["EMV"]["table"]
    choice = max(leaders, key=lambda a: emv_tbl[a])
    return {"votes": votes, "choice": choice, "emv": float(emv_tbl[choice])}
