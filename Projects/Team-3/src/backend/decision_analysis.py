"""Decision analysis per product using data stored in the SQLite database.

States of nature = demand regimes (Low / Medium / High); their probabilities and the demand
level of each state come from SQL queries on smart_inventory.db. Alternatives = order quantities.
Prints a markdown summary and writes decision_results.json.
"""
import json, sqlite3, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from services.decision_service import build_payoff_matrix, evaluate_criteria  # noqa: E402

ALTERNATIVES = [100, 150, 200, 250, 300]

def run(db_path=ROOT / "database" / "smart_inventory.db"):
    con = sqlite3.connect(db_path)
    probs = {s: p for s, p in con.execute("SELECT state, probability FROM demand_states")}
    results = []
    for pid, name, price, cost, hold, pen in con.execute(
            "SELECT product_id, product_name, unit_price, unit_cost, holding_cost_per_unit, "
            "stockout_penalty_per_unit FROM products ORDER BY product_id"):
        demands = {st: avg for st, avg in con.execute(
            "SELECT demand_regime, AVG(units_sold) FROM sales WHERE product_id=? GROUP BY demand_regime", (pid,))}
        product = {"unit_price": price, "unit_cost": cost, "holding_cost": hold,
                   "stockout_penalty": pen, "salvage_value": cost * 0.5}
        ev = evaluate_criteria(build_payoff_matrix(product, ALTERNATIVES, demands), probs)
        results.append({"product_id": pid, "product_name": name, "product": product,
                        "demands": {k: round(v, 1) for k, v in demands.items()}, "evaluation": ev})
    con.close()
    return probs, results

if __name__ == "__main__":
    probs, results = run()
    out = ROOT / "database" / "decision_results.json"
    out.write_text(json.dumps({"probabilities": probs, "results": results}, indent=1))
    print("Probabilities:", probs)
    for r in results:
        e = r["evaluation"]
        print(f"{r['product_name']:26s} demands={r['demands']} maximin={e['maximinWinner']['orderQty']:.0f} "
              f"maximax={e['maximaxWinner']['orderQty']:.0f} minimaxRegret={e['minimaxRegretWinner']['orderQty']:.0f} "
              f"EMV={e['emvWinner']['orderQty']:.0f} (EMV value {e['emvWinner']['emv']})")
