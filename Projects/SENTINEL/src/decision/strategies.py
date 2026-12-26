"""Allocation strategies A1-A3. A4 (ILP) lives in src/optimization/allocator.py."""
from __future__ import annotations

import numpy as np


def largest_remainder(shares: np.ndarray, total: int) -> np.ndarray:
    """Integer apportionment of `total` units proportional to `shares` (Hamilton / largest remainder)."""
    shares = np.asarray(shares, float)
    if total < 0:
        raise ValueError("total must be >= 0")
    if shares.sum() <= 0:
        shares = np.ones_like(shares)
    quota = shares / shares.sum() * total
    base = np.floor(quota).astype(int)
    rem = total - base.sum()
    order = np.argsort(-(quota - base), kind="stable")
    base[order[:rem]] += 1
    return base


def equal_allocation(n_areas: int, total: int) -> np.ndarray:
    return largest_remainder(np.ones(n_areas), total)


def demand_based(demand: np.ndarray, total: int) -> np.ndarray:
    return largest_remainder(demand, total)


def static_allocation(baseline_shares: np.ndarray, total: int) -> np.ndarray:
    """Frozen plan: shares measured on an early baseline period, never updated."""
    return largest_remainder(baseline_shares, total)
