"""
database/run_queries.py
=======================
Runs every statement in database/queries.sql against the DuckDB database and
prints the result tables. Used to verify the SQL analysis and to copy real
numbers into the report.

    python database/run_queries.py       # all statements
    python database/run_queries.py --only 4   # just Q4
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "database" / "bank_dss.duckdb"
SQL = ROOT / "database" / "queries.sql"

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 50)
pd.set_option("display.max_rows", 100)


def split_statements(text: str) -> list[tuple[str, str]]:
    """Split the file into (label, statement) pairs.

    A statement belongs to the most recent '-- ==== Qn' block header.
    """
    blocks: list[tuple[str, list[str]]] = []
    current_label = "PREAMBLE"
    buf: list[str] = []
    for line in text.splitlines():
        m = re.match(r"--\s*Q(\d+)\s", line)
        if m and line.strip().startswith("--"):
            if "".join(buf).strip():
                blocks.append((current_label, buf))
            current_label = f"Q{m.group(1)}"
            buf = []
            continue
        buf.append(line)
    if "".join(buf).strip():
        blocks.append((current_label, buf))

    statements: list[tuple[str, str]] = []
    for label, lines in blocks:
        chunk = "\n".join(lines)
        # keep the comment text so the printed output explains itself
        parts = [p.strip() for p in chunk.split(";") if p.strip()]
        for part in parts:
            sql = "\n".join(l for l in part.splitlines()
                            if not l.strip().startswith("--")).strip()
            if sql:
                statements.append((label, part))
    return statements


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None, help="run a single query label, e.g. 4")
    args = ap.parse_args()

    con = duckdb.connect(str(DB), read_only=True)
    statements = split_statements(SQL.read_text(encoding="utf-8"))
    ran = 0
    for label, block in statements:
        if args.only and label != f"Q{args.only}":
            continue
        comments = [l.lstrip("- ").strip() for l in block.splitlines()
                    if l.strip().startswith("--") and l.strip() != "--"]
        title = next((c for c in comments if c), "")
        sql = "\n".join(l for l in block.splitlines()
                        if not l.strip().startswith("--")).strip()
        print("\n" + "=" * 100)
        print(f"{label}: {title}")
        print("=" * 100)
        try:
            df = con.execute(sql).fetch_df()
        except Exception as exc:  # noqa: BLE001
            print(f"!! FAILED: {exc}")
            raise
        print(df.to_string(index=False))
        print(f"-- {len(df)} rows")
        ran += 1
    con.close()
    print(f"\nran {ran} statement(s)")


if __name__ == "__main__":
    main()
