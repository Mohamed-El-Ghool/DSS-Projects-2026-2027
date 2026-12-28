"""
database.py
===========
Creates / opens the SQLite database and gives the other modules simple helper functions.

    python src/database.py          -> (re)builds database/investment.db from schema.sql + seed.sql
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "investment.db"
SCHEMA_PATH = ROOT / "database" / "schema.sql"
SEED_PATH = ROOT / "database" / "seed.sql"


def get_connection(db_path: Path | str = DB_PATH) -> sqlite3.Connection:
    """Open a connection with foreign-key checking switched ON."""
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Path | str = DB_PATH, rebuild: bool = True) -> Path:
    """Build the database: run schema.sql (tables) then seed.sql (data)."""
    db_path = Path(db_path)
    if not SEED_PATH.exists():                       # seed.sql is created by data_preparation.py
        from data_preparation import main as make_data
        make_data()
    if rebuild and db_path.exists():
        db_path.unlink()
    conn = get_connection(db_path)
    try:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.executescript(SEED_PATH.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()
    return db_path


def ensure_db(db_path: Path | str = DB_PATH) -> Path:
    """Create the database only if it does not exist yet (used by the Streamlit app)."""
    db_path = Path(db_path)
    if not db_path.exists():
        init_db(db_path)
    return db_path


def read_sql(sql: str, conn: sqlite3.Connection, params=()) -> pd.DataFrame:
    return pd.read_sql_query(sql, conn, params=params)


def load_sales_flat(conn: sqlite3.Connection) -> pd.DataFrame:
    """Historical fact table joined with all dimensions (view v_sales_flat)."""
    return read_sql("SELECT * FROM v_sales_flat", conn)


def load_decision_inputs(conn: sqlite3.Connection):
    """Returns (alternatives, states, scenario_estimates) as DataFrames."""
    alts = read_sql("SELECT * FROM investment_alternatives ORDER BY alt_id", conn)
    states = read_sql("SELECT * FROM states_of_nature ORDER BY state_id", conn)
    scen = read_sql("""SELECT s.*, a.alt_name, a.alt_code, n.state_name
                       FROM scenario_estimates s
                       JOIN investment_alternatives a ON a.alt_id = s.alt_id
                       JOIN states_of_nature n ON n.state_id = s.state_id
                       ORDER BY s.alt_id, s.state_id""", conn)
    return alts, states, scen


if __name__ == "__main__":
    path = init_db()
    with get_connection(path) as c:
        for t in ["regions", "product_categories", "dim_date", "branches", "market_demand", "fact_sales",
                  "states_of_nature", "investment_alternatives", "scenario_estimates"]:
            n = c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            print(f"{t:26s} {n:6d} rows")
        print("foreign key violations:", c.execute("PRAGMA foreign_key_check").fetchall())
    print("Database ready:", path)
