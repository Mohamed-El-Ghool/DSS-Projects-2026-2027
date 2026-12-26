import numpy as np
import pytest

from src.decision.payoff import evaluate
from src.decision.strategies import demand_based, equal_allocation, largest_remainder, static_allocation
from src.optimization.allocator import ILPParams, optimize

D = np.array([100.0, 300.0, 200.0, 50.0])
Z = np.zeros(4)
ONE = np.ones(4)


def test_largest_remainder_sums_and_is_integer():
    for total in (0, 1, 7, 23, 100):
        x = largest_remainder(np.array([1.0, 2.0, 3.5, 0.2]), total)
        assert x.sum() == total and (x >= 0).all() and x.dtype.kind == "i"


def test_strategies():
    assert equal_allocation(4, 10).tolist() == [3, 3, 2, 2]
    assert demand_based(D, 13).sum() == 13
    assert static_allocation(np.array([1, 1, 1, 1.0]), 8).tolist() == [2, 2, 2, 2]


def test_ilp_constraints_hold():
    r = optimize(D, D * 1.2, Z + .1, ONE, cap=50.0, resources=12, params=ILPParams(min_units=1))
    assert r.status == "Optimal"
    x = r.allocation
    assert x.sum() <= 12 and (x >= 1).all() and x.dtype.kind == "i"


def test_ilp_respects_max_units():
    r = optimize(D, D, Z, ONE, cap=50.0, resources=12, params=ILPParams(min_units=0, max_units=3))
    assert r.allocation.max() <= 3


def test_ilp_infeasible_minimum_coverage():
    r = optimize(D, D, Z, ONE, cap=50.0, resources=3, params=ILPParams(min_units=1))
    assert r.status == "Infeasible" and r.allocation is None


def test_ilp_not_worse_than_baselines_on_its_objective_proxy():
    cap, R = 50.0, 11
    r = optimize(D, D, Z, ONE, cap=cap, resources=R, params=ILPParams(min_units=1, beta=0, alpha=0, mu=0))
    def unserved(x):
        return evaluate(x, D, cap)["unserved"]
    assert unserved(r.allocation) <= unserved(equal_allocation(4, R)) + 1e-9
    assert unserved(r.allocation) <= unserved(demand_based(D, R)) + 1e-9


def test_ilp_weights_prioritise_risky_area():
    p_high = np.array([0.0, 0.0, 0.9, 0.0])
    base = optimize(D, D, Z, Z, cap=50.0, resources=9, params=ILPParams(min_units=1, mu=0))
    risk = optimize(D, D, p_high, Z, cap=50.0, resources=9, params=ILPParams(min_units=1, mu=0, alpha=3))
    assert risk.allocation[2] >= base.allocation[2]


def test_ilp_unused_units_when_demand_small():
    r = optimize(np.array([10.0, 10.0]), np.array([10.0, 10.0]), Z[:2], ONE[:2], cap=50.0, resources=10, params=ILPParams(min_units=1))
    assert r.allocation.sum() < 10


def test_invalid_inputs():
    with pytest.raises(ValueError):
        optimize(D, D, Z, ONE, cap=0.0, resources=5)
    with pytest.raises(ValueError):
        optimize(D, D, Z, ONE, cap=10.0, resources=-1)


def test_comparison_with_baselines_on_real_context(predictor):
    from src.decision.analysis import analyze, build_context
    r = analyze(build_context(predictor, growth_pct=30), resources=45)
    cmp = {c["alternative"]: c["expected_unserved"] for c in r["comparison"]}
    assert cmp["A4"] <= cmp["A2"] and cmp["A4"] <= cmp["A1"] + 1e-6
    assert all(sum(v) <= 45 for v in r["allocations"].values())
    assert r["improvement_of_A4_pct"]["A2"] > 0


def test_infeasible_scenario_reported(predictor):
    from src.decision.analysis import analyze, build_context
    r = analyze(build_context(predictor), resources=8)
    assert r["ok"] is False and "minimum" in r["error"]
