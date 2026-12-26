"""
src/payoff.py
=============
The decision model of the project: alternatives, states of nature, the payoff
matrix, and the four decision criteria (Maximin, Maximax, Minimax Regret, EMV).

Everything here is plain Python (no UI, no database) so that the Streamlit app,
the report builder and the self-test all compute the same numbers.

Payoff unit: expected annual net profit in **thousands of euros per 1,000
customers targeted**, for one campaign under one state of nature.

    profit (k EUR / 1,000 customers) = 150 * conversion_rate - 4 * attempts

    150 = annual margin of one converted term deposit (EUR)
      4 = cost of one call attempt (agent time + line, EUR)
    attempts = average number of calls needed per targeted customer

The conversion rates below are the planning assumptions of the project. They are
deliberately more conservative than the response rates measured in the dataset,
because a segment chosen on the same data that measures it overstates its future
response (selection bias). The report explains the discount for each alternative
and shows the measured rates next to the assumptions.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from itertools import product

ALTERNATIVES = {
    "A1": {
        "en": "A1 - Call everyone, as today",
        "ar": "البديل الأول: الاتصال بجميع العملاء كما هو الحال الآن",
        "short": "Call everyone",
    },
    "A2": {
        "en": "A2 - Target past subscribers + students + retirees",
        "ar": "البديل الثاني: استهداف من استجاب سابقاً + الطلاب + المتقاعدين",
        "short": "Targeted segments",
    },
    "A3": {
        "en": "A3 - Mobile channel only, at most 2 attempts",
        "ar": "البديل الثالث: القناة المحمولة فقط وبحد أقصى محاولتين",
        "short": "Cheaper channel",
    },
}

STATES = {
    "favourable": {
        "en": "Favourable (low Euribor, deposits attractive)",
        "ar": "ظروف مواتية (يوريبور منخفض، الودائع جاذبة)",
    },
    "neutral": {
        "en": "Neutral (mid Euribor)",
        "ar": "ظروف متوسطة",
    },
    "unfavourable": {
        "en": "Unfavourable (high Euribor, deposits unattractive)",
        "ar": "ظروف غير مواتية (يوريبور مرتفع)",
    },
}
STATE_ORDER = ["favourable", "neutral", "unfavourable"]

# --- model assumptions -------------------------------------------------
MARGIN_PER_CONVERSION = 150.0   # EUR per converted deposit, per year
COST_PER_CALL = 4.0             # EUR per call attempt

ATTEMPTS = {"A1": 2.57, "A2": 2.20, "A3": 1.40}

# planning conversion rates (share of targeted customers who subscribe)
CONVERSION_ASSUMPTIONS = {
    "A1": {"favourable": 0.129, "neutral": 0.109, "unfavourable": 0.082},
    "A2": {"favourable": 0.152, "neutral": 0.125, "unfavourable": 0.092},
    "A3": {"favourable": 0.111, "neutral": 0.097, "unfavourable": 0.084},
}

# response rates actually measured in bank-additional-full.csv (same segment
# definitions, whole dataset), used for the comparison table in the report
MEASURED_CONVERSION = {"A1": 0.1127, "A2": 0.3797, "A3": 0.1610}
MEASURED_CUSTOMERS = {"A1": 41188, "A2": 3692, "A3": 18436}

# the payoff matrix as used in the report and the app (k EUR per 1,000 customers)
PAYOFF_MATRIX = {
    "A1": {"favourable": 9, "neutral": 6, "unfavourable": 2},
    "A2": {"favourable": 14, "neutral": 10, "unfavourable": 5},
    "A3": {"favourable": 11, "neutral": 9, "unfavourable": 7},
}

BASE_PROBABILITIES = {"favourable": 0.30, "neutral": 0.40, "unfavourable": 0.30}


def _round_half_up(value: float) -> int:
    """Round to the nearest integer, .5 going up (8.95 -> 9)."""
    return int(Decimal(str(round(value, 6))).quantize(Decimal("1"),
                                                      rounding=ROUND_HALF_UP))


def payoff_from_assumptions() -> dict[str, dict[str, dict[str, float]]]:
    """Rebuild every cell of the matrix from the assumptions."""
    out: dict[str, dict[str, dict[str, float]]] = {}
    for alt in ALTERNATIVES:
        out[alt] = {}
        for state in STATE_ORDER:
            conv = CONVERSION_ASSUMPTIONS[alt][state]
            raw = MARGIN_PER_CONVERSION * conv - COST_PER_CALL * ATTEMPTS[alt]
            out[alt][state] = {"conversion": conv, "raw": round(raw, 3),
                               "payoff": _round_half_up(raw)}
    return out


def matrix() -> dict[str, dict[str, int]]:
    return {a: {s: PAYOFF_MATRIX[a][s] for s in STATE_ORDER} for a in ALTERNATIVES}


def check_matrix() -> list[str]:
    """Return a list of cells where the matrix and the assumptions disagree."""
    rebuilt = payoff_from_assumptions()
    problems = []
    for alt in ALTERNATIVES:
        for state in STATE_ORDER:
            if rebuilt[alt][state]["payoff"] != PAYOFF_MATRIX[alt][state]:
                problems.append(
                    f"{alt}/{state}: matrix {PAYOFF_MATRIX[alt][state]} vs "
                    f"model {rebuilt[alt][state]['raw']}"
                )
    return problems


def criteria(probs: dict[str, float] | None = None) -> dict:
    """Compute the four decision criteria on the payoff matrix."""
    probs = probs or BASE_PROBABILITIES
    m = matrix()
    alts = list(ALTERNATIVES)

    row_min = {a: min(m[a].values()) for a in alts}
    row_max = {a: max(m[a].values()) for a in alts}
    maximin = max(alts, key=lambda a: (row_min[a], sum(m[a].values())))

    maximax = max(alts, key=lambda a: (row_max[a], row_min[a]))

    col_best = {s: max(m[a][s] for a in alts) for s in STATE_ORDER}
    regret = {a: {s: col_best[s] - m[a][s] for s in STATE_ORDER} for a in alts}
    max_regret = {a: max(regret[a].values()) for a in alts}
    minimax_regret = min(alts, key=lambda a: (max_regret[a], sum(m[a].values())))

    emv = {a: round(sum(m[a][s] * probs[s] for s in STATE_ORDER), 4) for a in alts}
    best_emv = max(alts, key=lambda a: emv[a])

    return {
        "matrix": m,
        "row_min": row_min,
        "row_max": row_max,
        "maximin": maximin,
        "maximax": maximax,
        "col_best": col_best,
        "regret": regret,
        "max_regret": max_regret,
        "minimax_regret": minimax_regret,
        "emv": emv,
        "best_emv": best_emv,
        "probs": probs,
    }


def emv_curve(p_neutral: float = 0.40, steps: int = 21) -> list[dict]:
    """EMV of each alternative as P(favourable) moves, P(neutral) held fixed."""
    rows = []
    for i in range(steps):
        p_fav = round(i / (steps - 1) * (1 - p_neutral), 4)
        p_unf = round(1 - p_neutral - p_fav, 4)
        if p_unf < 0:
            continue
        res = criteria({"favourable": p_fav, "neutral": p_neutral,
                        "unfavourable": p_unf})
        rows.append({"p_favourable": p_fav, "p_neutral": p_neutral,
                     "p_unfavourable": p_unf,
                     **{a: res["emv"][a] for a in ALTERNATIVES},
                     "best": res["best_emv"]})
    return rows


def indifference_points(p_neutral: float = 0.40) -> dict[str, tuple[float, float] | None]:
    """Approximate the P(favourable) ranges where each alternative wins the EMV."""
    curve = emv_curve(p_neutral, steps=201)
    ranges: dict[str, list[float]] = {}
    for row in curve:
        ranges.setdefault(row["best"], []).append(row["p_favourable"])
    return {a: (min(v), max(v)) for a, v in ranges.items()}


def _self_test() -> None:
    problems = check_matrix()
    assert not problems, problems
    res = criteria()
    assert res["maximin"] == "A3" and res["row_min"]["A3"] == 7, res["maximin"]
    assert res["maximax"] == "A2" and res["row_max"]["A2"] == 14, res["maximax"]
    assert res["minimax_regret"] == "A2" and res["max_regret"]["A2"] == 2, \
        res["max_regret"]
    assert res["best_emv"] == "A2", res["emv"]
    assert abs(res["emv"]["A1"] - 5.7) < 1e-9
    assert abs(res["emv"]["A2"] - 9.7) < 1e-9
    assert abs(res["emv"]["A3"] - 9.0) < 1e-9
    print("payoff self-test OK")
    print(f"maximin        -> {res['maximin']} (worst case {res['row_min'][res['maximin']]})")
    print(f"maximax        -> {res['maximax']} (best case {res['row_max'][res['maximax']]})")
    print(f"minimax regret -> {res['minimax_regret']} (max regret {res['max_regret'][res['minimax_regret']]})")
    print("EMV(0.3/0.4/0.3) -> " + ", ".join(f"{a} {res['emv'][a]:.1f}" for a in ALTERNATIVES))
    print("best EMV       ->", res["best_emv"])


if __name__ == "__main__":
    _self_test()
