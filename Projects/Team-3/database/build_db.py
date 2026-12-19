"""Create smart_inventory.db from the CSV dataset using schema.sql."""
import csv, sqlite3, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CSV = HERE.parent / "dataset" / "smart_inventory_dataset.csv"
DB = HERE / "smart_inventory.db"

def main():
    rows = list(csv.DictReader(CSV.open(encoding="utf-8-sig")))
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript((HERE / "schema.sql").read_text(encoding="utf-8"))

    stores, products = {}, {}
    for r in rows:
        stores[r["store_id"]] = (r["store_id"], r["store_name"], r["region"])
        p = (r["product_id"], r["product_name"], r["category"], float(r["unit_price"]),
             float(r["unit_cost"]), float(r["holding_cost_per_unit"]),
             float(r["stockout_penalty_per_unit"]))
        if products.setdefault(r["product_id"], p) != p:
            sys.exit(f"Product {r['product_id']} has inconsistent attributes")
    con.executemany("INSERT INTO stores VALUES (?,?,?)", stores.values())
    con.executemany("INSERT INTO products VALUES (?,?,?,?,?,?,?)", products.values())
    con.executemany(
        "INSERT INTO sales VALUES (?,?,?,?,?,?,?,?,?)",
        [(int(r["sale_id"]), r["date"], int(r["year"]), r["quarter"], r["month"],
          r["store_id"], r["product_id"], r["demand_regime"], int(float(r["units_sold"])))
         for r in rows])
    con.execute("""INSERT INTO demand_states
        SELECT demand_regime, COUNT(*), ROUND(COUNT(*) * 1.0 / (SELECT COUNT(*) FROM sales), 4)
        FROM sales GROUP BY demand_regime""")
    con.commit()
    for t in ("stores", "products", "sales", "demand_states"):
        print(t, con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0], "rows")
    con.close()

if __name__ == "__main__":
    main()
