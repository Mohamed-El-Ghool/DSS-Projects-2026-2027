"""Classic decision-under-uncertainty criteria. Pure functions on a payoff matrix (rows = alternatives,
columns = states of nature, higher payoff = better). Ties: all tied alternatives are reported in `ties`;
`index` is the first one in row order (deterministic)."""
from __future__ import annotations

import numpy as np

TOL = 1e-9


def _as_matrix(payoff) -> np.ndarray:
    m = np.asarray(payoff, dtype=float)
    if m.ndim != 2 or m.shape[0] < 1 or m.shape[1] < 1:
        raise ValueError("payoff must be a non-empty 2-D matrix (alternatives x states)")
    if not np.isfinite(m).all():
        raise ValueError("payoff contains NaN or infinite values")
    return m


def _pick(scores: np.ndarray) -> dict:
    best = scores.max()
    ties = [int(i) for i in np.where(np.abs(scores - best) <= TOL)[0]]
    return {"index": ties[0], "value": float(best), "scores": [float(s) for s in scores], "ties": ties}


def maximin(payoff) -> dict:
    """Pessimist: maximise the worst-case payoff."""
    return _pick(_as_matrix(payoff).min(axis=1))


def maximax(payoff) -> dict:
    """Optimist: maximise the best-case payoff."""
    return _pick(_as_matrix(payoff).max(axis=1))


def regret_matrix(payoff) -> np.ndarray:
    """regret[i, j] = best payoff in state j - payoff[i, j] (>= 0)."""
    m = _as_matrix(payoff)
    return m.max(axis=0, keepdims=True) - m


def minimax_regret(payoff) -> dict:
    """Minimise the maximum regret."""
    r = regret_matrix(payoff)
    max_reg = r.max(axis=1)
    scores = -max_reg
    res = _pick(scores)
    res["value"] = float(max_reg[res["index"]])
    res["scores"] = [float(x) for x in max_reg]
    return res


def validate_probabilities(probs, n_states: int) -> np.ndarray:
    p = np.asarray(probs, dtype=float)
    if p.shape != (n_states,):
        raise ValueError(f"expected {n_states} probabilities, got {p.shape}")
    if not np.isfinite(p).all() or (p < 0).any():
        raise ValueError("probabilities must be finite and non-negative")
    if abs(p.sum() - 1.0) > 1e-6:
        raise ValueError(f"probabilities must sum to 1 (got {p.sum():.6f})")
    return p


def emv(payoff, probs) -> dict:
    """Expected monetary value (here: expected utility) = sum_j p_j * payoff[i, j]."""
    m = _as_matrix(payoff)
    p = validate_probabilities(probs, m.shape[1])
    return _pick(m @ p)


def laplace(payoff) -> dict:
    """Extra: equal probabilities."""
    m = _as_matrix(payoff)
    return _pick(m.mean(axis=1))


def hurwicz(payoff, alpha: float = 0.5) -> dict:
    """Extra: alpha * best + (1 - alpha) * worst (alpha = optimism)."""
    if not 0 <= alpha <= 1:
        raise ValueError("alpha must be in [0, 1]")
    m = _as_matrix(payoff)
    return _pick(alpha * m.max(axis=1) + (1 - alpha) * m.min(axis=1))
