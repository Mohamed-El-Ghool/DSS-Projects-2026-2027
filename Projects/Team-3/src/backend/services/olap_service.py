import csv
from pathlib import Path
from typing import Any, Dict, List, Optional


def _to_float(value: Any, default: float = 0.0) -> float:
    if value is None or value == "":
        return default
    try:
        cleaned = str(value).replace(",", "").strip()
        return float(cleaned)
    except (ValueError, TypeError):
        return default


def _pick_field(row: Dict[str, Any], candidates: List[str], default: Any = "") -> Any:
    lower_map = {str(k).strip().lower(): v for k, v in row.items()}
    for name in candidates:
        key = name.strip().lower()
        if key in lower_map and lower_map[key] not in (None, ""):
            return lower_map[key]
    return default


def load_raw_records(csv_path: Path) -> List[Dict[str, Any]]:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found at: {path}")

    records: List[Dict[str, Any]] = []
    with path.open(mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for raw_row in reader:
            product_id = str(_pick_field(raw_row, ["product_id", "prod_id", "sku"], "")).strip()
            product_name = str(_pick_field(raw_row, ["product_name", "product", "item_name"], product_id)).strip()
            store_id = str(_pick_field(raw_row, ["store_id", "branch_id"], "")).strip()
            store_name = str(_pick_field(raw_row, ["store_name", "store", "branch", "branch_name"], store_id)).strip()
            region = str(_pick_field(raw_row, ["region", "area", "governorate"], "Unknown")).strip()
            quarter = str(_pick_field(raw_row, ["quarter", "qtr", "period"], "Unknown")).strip()

            units = _to_float(_pick_field(raw_row, ["total_units", "units_sold", "units", "quantity", "qty"], 0.0))
            revenue = _to_float(_pick_field(raw_row, ["total_revenue", "revenue", "sales", "amount"], 0.0))

            records.append(
                {
                    "product_id": product_id,
                    "product_name": product_name,
                    "store_id": store_id,
                    "store_name": store_name,
                    "region": region,
                    "quarter": quarter,
                    "total_units": units,
                    "total_revenue": revenue,
                    "raw": raw_row,
                }
            )
    return records


def _aggregate_rows(records: List[Dict[str, Any]], key_fn, label_fn) -> List[Dict[str, Any]]:
    grouped: Dict[Any, Dict[str, Any]] = {}
    for rec in records:
        k = key_fn(rec)
        if k not in grouped:
            grouped[k] = {
                "label": label_fn(rec),
                "total_units": 0.0,
                "total_revenue": 0.0,
            }
        grouped[k]["total_units"] += rec["total_units"]
        grouped[k]["total_revenue"] += rec["total_revenue"]

    result = list(grouped.values())
    for item in result:
        item["total_units"] = round(item["total_units"], 2)
        item["total_revenue"] = round(item["total_revenue"], 2)
    return result


def run_rollup(records: List[Dict[str, Any]], group_by: str = "region_quarter") -> List[Dict[str, Any]]:
    if group_by == "region":
        return _aggregate_rows(records, lambda r: r["region"], lambda r: r["region"])
    if group_by == "quarter":
        return _aggregate_rows(records, lambda r: r["quarter"], lambda r: r["quarter"])
    if group_by == "product":
        return _aggregate_rows(
            records,
            lambda r: r["product_id"] or r["product_name"],
            lambda r: r["product_name"] or r["product_id"],
        )
    return _aggregate_rows(
        records,
        lambda r: (r["region"], r["quarter"]),
        lambda r: f"{r['region']} - {r['quarter']}",
    )


def run_drilldown(records: List[Dict[str, Any]], quarter_filter: Optional[str] = "Q3") -> List[Dict[str, Any]]:
    filtered = records
    if quarter_filter:
        q_norm = quarter_filter.strip().lower()
        filtered = [r for r in records if r["quarter"].strip().lower() == q_norm]
    return _aggregate_rows(
        filtered,
        lambda r: (r["quarter"], r["region"], r["store_name"] or r["store_id"], r["product_name"] or r["product_id"]),
        lambda r: f"{r['quarter']} | {r['region']} | {r['store_name'] or r['store_id']} | {r['product_name'] or r['product_id']}",
    )


def run_slice(records: List[Dict[str, Any]], dimension: str, value: Any) -> List[Dict[str, Any]]:
    dim = (dimension or "").strip().lower()
    val_norm = str(value).strip().lower()
    filtered = [r for r in records if str(r.get(dim, "")).strip().lower() == val_norm]
    return _aggregate_rows(
        filtered,
        lambda r: (r["product_name"] or r["product_id"], r["quarter"]),
        lambda r: f"{r['product_name'] or r['product_id']} ({r['quarter']})",
    )


def run_dice(records: List[Dict[str, Any]], dice_params: Dict[str, List[str]]) -> List[Dict[str, Any]]:
    products = {str(x).strip().lower() for x in (dice_params.get("products") or [])}
    stores = {str(x).strip().lower() for x in (dice_params.get("stores") or [])}
    quarters = {str(x).strip().lower() for x in (dice_params.get("quarters") or [])}
    regions = {str(x).strip().lower() for x in (dice_params.get("regions") or [])}

    def matches(r: Dict[str, Any]) -> bool:
        if products:
            p_id = r["product_id"].strip().lower()
            p_name = r["product_name"].strip().lower()
            if p_id not in products and p_name not in products:
                return False
        if stores:
            s_id = r["store_id"].strip().lower()
            s_name = r["store_name"].strip().lower()
            if s_id not in stores and s_name not in stores:
                return False
        if quarters and r["quarter"].strip().lower() not in quarters:
            return False
        if regions and r["region"].strip().lower() not in regions:
            return False
        return True

    filtered = [r for r in records if matches(r)]
    return _aggregate_rows(
        filtered,
        lambda r: (r["product_name"] or r["product_id"], r["store_name"] or r["store_id"], r["quarter"]),
        lambda r: f"{r['product_name'] or r['product_id']} | {r['store_name'] or r['store_id']} | {r['quarter']}",
    )