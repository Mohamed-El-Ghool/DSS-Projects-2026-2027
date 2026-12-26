"""
src/data_quality.py
===================
Lab 4 ("Finding the defects") applied to this project's own data.

Runs every rule in database/data_quality.sql against the real database, prints
the result, and writes database/data_quality_results.md.

    python src/data_quality.py

The counts are read from the database; nothing here is typed by hand.
"""

from __future__ import annotations

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "database" / "bank_dss.duckdb"
SQL = ROOT / "database" / "data_quality.sql"
OUT = ROOT / "database" / "data_quality_results.md"


def statements() -> list[str]:
    text = SQL.read_text(encoding="utf-8")
    body = "\n".join(line for line in text.splitlines() if not line.strip().startswith("--"))
    return [s.strip() for s in body.split(";") if s.strip()]


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)
    rows: list[tuple[str, str]] = []
    summary = None
    for stmt in statements():
        df = con.execute(stmt).df()
        if list(df.columns) == ["total_rows", "bad_age", "zero_duration", "unknown_job",
                               "unknown_education", "unknown_default", "pdays_vs_poutcome",
                               "over_30_minutes"]:
            summary = df.iloc[0].to_dict()
            continue
        for _, r in df.iterrows():
            value = r["defects"]
            rows.append((str(r["rule"]), f"{int(value):,}" if value == int(value) else f"{value:,.0f}"))
    con.close()

    lines = ["# Lab 4 - Data-quality report on our own dataset\n",
             f"Source: `database/bank_dss.duckdb`, table `campaign`, "
             f"{summary['total_rows']:,} rows. Every count below is returned by "
             "`database/data_quality.sql`; run `python src/data_quality.py` to reproduce.\n",
             "| defect class and rule | rows affected |",
             "|---|---:|"]
    for rule, value in rows:
        lines.append(f"| {rule} | {value} |")
    lines.append("")
    if summary:
        lines.append("## DQ7 - one query that scores the whole file\n")
        lines.append("| column | count |")
        lines.append("|---|---:|")
        for k, v in summary.items():
            lines.append(f"| {k} | {int(v):,} |")
        lines.append("")
    text = "\n".join(lines)
    OUT.write_text(text, encoding="utf-8")
    print(text)
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
