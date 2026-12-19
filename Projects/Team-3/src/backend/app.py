import sqlite3
import sys
from pathlib import Path
from typing import Any, Dict, List
from flask import Flask, jsonify, request
from flask_cors import CORS

from config import Config
from services.olap_service import (
    load_raw_records,
    run_dice,
    run_drilldown,
    run_rollup,
    run_slice,
)
from services.decision_service import (
    build_payoff_matrix,
    evaluate_criteria,
)

# SQL analysis runs on the SQLite database (see /database)
DB_DIR = Path(__file__).resolve().parents[2] / "database"
sys.path.insert(0, str(DB_DIR))

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": Config.CORS_ORIGINS}})


def _build_catalog_from_records(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    total_revenue = round(sum(r["total_revenue"] for r in records), 2)
    total_units = round(sum(r["total_units"] for r in records), 2)

    products_map: Dict[str, Dict[str, Any]] = {}
    stores_map: Dict[str, Dict[str, Any]] = {}

    for rec in records:
        pid = rec["product_id"] or rec["product_name"] or "UNKNOWN_PROD"
        pname = rec["product_name"] or pid
        if pid not in products_map:
            raw = rec.get("raw", {})
            products_map[pid] = {
                "product_id": pid,
                "product_name": pname,
                "total_units": 0.0,
                "total_revenue": 0.0,
                "unit_price": raw.get("unit_price") or raw.get("selling_price") or raw.get("price") or 100.0,
                "unit_cost": raw.get("unit_cost") or raw.get("cost_price") or raw.get("cost") or 65.0,
                "holding_cost": raw.get("holding_cost") or raw.get("carrying_cost") or 2.0,
                "stockout_penalty": raw.get("stockout_penalty") or raw.get("shortage_cost") or 5.0,
                "salvage_value": raw.get("salvage_value") or raw.get("salvage_price") or 32.5,
                "demand_means": {
                    "Low": 120.0,
                    "Medium": 200.0,
                    "High": 280.0,
                },
            }
        products_map[pid]["total_units"] = round(products_map[pid]["total_units"] + rec["total_units"], 2)
        products_map[pid]["total_revenue"] = round(products_map[pid]["total_revenue"] + rec["total_revenue"], 2)

        sid = rec["store_id"] or rec["store_name"] or "UNKNOWN_STORE"
        sname = rec["store_name"] or sid
        if sid not in stores_map:
            stores_map[sid] = {
                "store_id": sid,
                "store_name": sname,
                "region": rec["region"] or "Unknown",
                "total_units": 0.0,
                "total_revenue": 0.0,
            }
        stores_map[sid]["total_units"] = round(stores_map[sid]["total_units"] + rec["total_units"], 2)
        stores_map[sid]["total_revenue"] = round(stores_map[sid]["total_revenue"] + rec["total_revenue"], 2)

    return {
        "META": {
            "TOTAL_REVENUE": total_revenue,
            "TOTAL_UNITS_SOLD": total_units,
            "RECORDS_COUNT": len(records),
        },
        "PRODUCTS": list(products_map.values()),
        "STORES": list(stores_map.values()),
        "HISTORICAL_PROBABILITIES": {
            "Low": 0.2667,
            "Medium": 0.4333,
            "High": 0.3000,
        },
        "DECISION_CONFIG": {
            "ORDER_ALTERNATIVES": [100, 150, 200, 250, 300],
        },
        "RAW_DATA": records,
    }


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "service": "Smart Inventory Replenishment DSS"})


@app.get("/api/bootstrap")
def bootstrap():
    try:
        records = load_raw_records(Config.DATA_PATH)
        payload = _build_catalog_from_records(records)
        return jsonify(payload)
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 404
    except Exception as exc:
        return jsonify({"error": f"Failed to load dataset: {exc}"}), 500


@app.get("/api/sql")
def sql_analysis():
    """Run every query of database/queries.sql on smart_inventory.db and return the results."""
    try:
        from run_queries import run_all
        db_path = DB_DIR / "smart_inventory.db"
        if not db_path.exists():
            return jsonify({"error": "Database not found. Run database/build_db.py first."}), 404
        queries = run_all(db_path)
        return jsonify({"queries": [
            {"id": q["id"], "section": q["section"], "title": q["title"], "sql": q["sql"],
             "columns": q["columns"], "rows": q["rows"]} for q in queries]})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.post("/api/olap")
def olap_endpoint():
    try:
        body = request.get_json(silent=True) or {}
        op = str(body.get("operation", "rollup")).strip().lower()
        records = load_raw_records(Config.DATA_PATH)

        if op == "drilldown":
            quarter_filter = body.get("quarterFilter", "Q3")
            rows = run_drilldown(records, quarter_filter)
        elif op == "slice":
            dimension = body.get("dimension", "region")
            value = body.get("value", "Greater Cairo")
            rows = run_slice(records, dimension, value)
        elif op == "dice":
            dice_params = body.get("diceParams") or {
                "products": ["PRD-104", "PRD-106"],
                "stores": ["Cairo Branch", "Alex Branch"],
                "quarters": ["Q2", "Q3"],
            }
            rows = run_dice(records, dice_params)
        else:
            group_by = body.get("groupBy", "region_quarter")
            rows = run_rollup(records, group_by)

        return jsonify({"operation": op, "results": rows})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@app.post("/api/decision/evaluate")
def decision_evaluate():
    try:
        body = request.get_json(silent=True) or {}
        product = body.get("product") or {}
        alternatives = body.get("alternatives") or [100, 150, 200, 250, 300]
        demands = body.get("demands") or {"Low": 120, "Medium": 200, "High": 280}
        probabilities = body.get("probabilities") or {"Low": 0.2667, "Medium": 0.4333, "High": 0.3000}

        matrix = build_payoff_matrix(product, alternatives, demands)
        evaluated = evaluate_criteria(matrix, probabilities)
        return jsonify(evaluated)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


if __name__ == "__main__":
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)