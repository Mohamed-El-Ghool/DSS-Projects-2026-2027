from typing import Any, Dict, List, Optional


def _to_float(value: Any, default: float = 0.0) -> float:
    if value is None or value == "":
        return default
    try:
        return float(str(value).replace(",", "").strip())
    except (ValueError, TypeError):
        return default


def _extract_product_economics(product: Dict[str, Any]) -> Dict[str, float]:
    unit_price = _to_float(
        product.get("unit_price") or product.get("selling_price") or product.get("price"),
        100.0,
    )
    unit_cost = _to_float(
        product.get("unit_cost") or product.get("cost_price") or product.get("cost"),
        unit_price * 0.65,
    )
    holding_cost = _to_float(
        product.get("holding_cost") or product.get("carrying_cost"),
        2.0,
    )
    stockout_penalty = _to_float(
        product.get("stockout_penalty") or product.get("shortage_cost"),
        5.0,
    )
    salvage_value = _to_float(
        product.get("salvage_value") or product.get("salvage_price"),
        unit_cost * 0.5,
    )
    return {
        "unit_price": unit_price,
        "unit_cost": unit_cost,
        "holding_cost": holding_cost,
        "stockout_penalty": stockout_penalty,
        "salvage_value": salvage_value,
    }


def calculate_single_payoff(order_qty: float, demand: float, econ: Dict[str, float]) -> float:
    q = _to_float(order_qty, 0.0)
    d = _to_float(demand, 0.0)

    sold_units = min(q, d)
    leftover_units = max(0.0, q - d)
    shortage_units = max(0.0, d - q)

    # Same formula as the dashboard (js/engine/decisionEngine.js):
    # profit margin on units sold, minus holding cost on leftover units,
    # minus the stockout penalty on unmet demand.
    unit_margin = econ["unit_price"] - econ["unit_cost"]
    payoff = (
        sold_units * unit_margin
        - leftover_units * econ["holding_cost"]
        - shortage_units * econ["stockout_penalty"]
    )
    return round(payoff, 2)


def build_payoff_matrix(
    product: Dict[str, Any],
    order_alternatives: List[float],
    demands: Dict[str, float],
) -> List[Dict[str, Any]]:
    econ = _extract_product_economics(product)
    states = ["Low", "Medium", "High"]

    matrix_rows: List[Dict[str, Any]] = []
    for qty in order_alternatives:
        q_val = _to_float(qty, 0.0)
        payoffs: Dict[str, float] = {}
        for state in states:
            d_val = _to_float(demands.get(state), 0.0)
            payoffs[state] = calculate_single_payoff(q_val, d_val, econ)

        matrix_rows.append(
            {
                "orderQty": q_val,
                "payoffs": payoffs,
            }
        )
    return matrix_rows


def evaluate_criteria(
    matrix_rows: List[Dict[str, Any]],
    probabilities: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    if not matrix_rows:
        return {
            "rows": [],
            "maximinWinner": None,
            "maximaxWinner": None,
            "minimaxRegretWinner": None,
            "emvWinner": None,
        }

    probs = probabilities or {"Low": 0.2667, "Medium": 0.4333, "High": 0.3000}
    p_low = _to_float(probs.get("Low"), 0.0)
    p_med = _to_float(probs.get("Medium"), 0.0)
    p_high = _to_float(probs.get("High"), 0.0)

    states = ["Low", "Medium", "High"]
    best_by_state = {
        st: max(_to_float(row["payoffs"].get(st), 0.0) for row in matrix_rows)
        for st in states
    }

    evaluated_rows: List[Dict[str, Any]] = []
    for row in matrix_rows:
        payoffs = {st: _to_float(row["payoffs"].get(st), 0.0) for st in states}
        regrets = {st: round(best_by_state[st] - payoffs[st], 2) for st in states}

        min_payoff = round(min(payoffs.values()), 2)
        max_payoff = round(max(payoffs.values()), 2)
        max_regret = round(max(regrets.values()), 2)
        emv = round(
            payoffs["Low"] * p_low + payoffs["Medium"] * p_med + payoffs["High"] * p_high,
            2,
        )

        evaluated_rows.append(
            {
                "orderQty": row["orderQty"],
                "payoffs": payoffs,
                "regrets": regrets,
                "minPayoff": min_payoff,
                "maxPayoff": max_payoff,
                "maxRegret": max_regret,
                "emv": emv,
            }
        )

    maximin_winner = max(evaluated_rows, key=lambda r: r["minPayoff"])
    maximax_winner = max(evaluated_rows, key=lambda r: r["maxPayoff"])
    minimax_regret_winner = min(evaluated_rows, key=lambda r: r["maxRegret"])
    emv_winner = max(evaluated_rows, key=lambda r: r["emv"])

    return {
        "rows": evaluated_rows,
        "maximinWinner": maximin_winner,
        "maximaxWinner": maximax_winner,
        "minimaxRegretWinner": minimax_regret_winner,
        "emvWinner": emv_winner,
    }