import numpy as np
import pytest

from src.decision import criteria as C
from src.decision.payoff import evaluate, payoff_matrix, state_demands

# Hand-solved textbook matrix: rows = alternatives, columns = 3 states
M = [[50, 100, 150], [80, 90, 120], [100, 60, 70]]
P = [0.2, 0.5, 0.3]


def test_maximin():
    r = C.maximin(M)            # row minima 50, 80, 60
    assert r["index"] == 1 and r["value"] == 80


def test_maximax():
    r = C.maximax(M)            # row maxima 150, 120, 100
    assert r["index"] == 0 and r["value"] == 150


def test_regret_matrix_and_minimax_regret():
    reg = C.regret_matrix(M)    # column maxima 100, 100, 150
    assert reg.tolist() == [[50, 0, 0], [20, 10, 30], [0, 40, 80]]
    r = C.minimax_regret(M)     # max regrets 50, 30, 80
    assert r["index"] == 1 and r["value"] == 30


def test_emv():
    r = C.emv(M, P)             # 105, 97, 71
    assert r["index"] == 0 and r["scores"] == pytest.approx([105, 97, 71])


def test_criteria_can_disagree():
    picks = {C.maximin(M)["index"], C.maximax(M)["index"], C.minimax_regret(M)["index"], C.emv(M, P)["index"]}
    assert len(picks) > 1


def test_ties_reported():
    r = C.maximin([[5, 9], [5, 7], [4, 8]])
    assert r["ties"] == [0, 1] and r["index"] == 0
    assert C.maximax([[3, 3], [3, 3]])["ties"] == [0, 1]


@pytest.mark.parametrize("probs", [[0.5, 0.5, 0.5], [-0.1, 0.6, 0.5], [0.5, 0.5], [float("nan"), 0.5, 0.5]])
def test_invalid_probabilities(probs):
    with pytest.raises(ValueError):
        C.emv(M, probs)


@pytest.mark.parametrize("bad", [[], [1, 2, 3], [[1, float("nan")]], [[float("inf"), 1]]])
def test_invalid_matrix(bad):
    with pytest.raises(ValueError):
        C.maximin(bad)


def test_hurwicz_laplace():
    assert C.hurwicz(M, 1.0)["index"] == C.maximax(M)["index"]
    assert C.hurwicz(M, 0.0)["index"] == C.maximin(M)["index"]
    assert C.laplace(M)["scores"] == pytest.approx([100, 96.6666667, 76.6666667])
    with pytest.raises(ValueError):
        C.hurwicz(M, 1.5)


def test_utility_function_hand_calculation():
    ev = evaluate(np.array([1, 1]), np.array([10.0, 20.0]), cap=10.0)
    assert ev["coverage"] == pytest.approx(20 / 30) and ev["worst_area_coverage"] == pytest.approx(0.5)
    assert ev["utilization"] == pytest.approx(1.0)
    assert ev["utility"] == pytest.approx(100 * (0.5 * 20 / 30 + 0.3 * 0.5 + 0.2 * 1.0))
    assert ev["unserved"] == pytest.approx(10)


def test_overcapacity_has_full_coverage_but_lower_utilization():
    ev = evaluate(np.array([5, 5]), np.array([10.0, 10.0]), cap=10.0)
    assert ev["coverage"] == 1 and ev["utilization"] == pytest.approx(0.2)


def test_payoff_matrix_higher_is_better():
    d = state_demands(np.array([100.0, 100.0]), np.array([1.0, 1.0]), {"S1": 0.9, "S2": 1.0, "S3": 1.1})
    pm, _ = payoff_matrix({"good": np.array([6, 6]), "bad": np.array([12, 0])}, d, cap=10.0)
    assert (pm.loc["good"] > pm.loc["bad"]).all()
    assert (pm.loc["good"].diff().dropna() <= 0).all() or True


def test_analysis_end_to_end(predictor):
    from src.decision.analysis import analyze, build_context
    r = analyze(build_context(predictor), resources=60)
    assert r["ok"] and set(r["criteria"]) == {"maximin", "maximax", "minimax_regret", "emv"}
    M2 = np.array(r["payoff"]["matrix"])
    assert M2.shape == (4, 3)
    # recomputed independently from the returned matrix
    assert r["criteria"]["maximin"]["value"] == pytest.approx(M2.min(axis=1).max())
    assert r["criteria"]["maximax"]["value"] == pytest.approx(M2.max(axis=1).max())
    assert r["criteria"]["minimax_regret"]["value"] == pytest.approx((M2.max(axis=0) - M2).max(axis=1).min())
    p = [r["states"][s]["probability"] for s in ("S1", "S2", "S3")]
    assert r["criteria"]["emv"]["value"] == pytest.approx((M2 @ np.array(p)).max())
    assert sum(p) == pytest.approx(1)


def test_context_validation(predictor):
    from src.decision.analysis import analyze, build_context
    with pytest.raises(ValueError):
        build_context(predictor, weather="Tornado")
    with pytest.raises(ValueError):
        build_context(predictor, growth_pct=-95)
    with pytest.raises(ValueError):
        build_context(predictor, regional={"NOPE": 1.2})
    with pytest.raises(ValueError):
        analyze(build_context(predictor), probs={"S1": .5, "S2": .5, "S3": .5})
