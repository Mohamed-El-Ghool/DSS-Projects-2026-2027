"""
sql_analysis.py
===============
Reads database/analysis_queries.sql (the single source of truth for all analysis queries),
splits it into separate queries and runs them on the SQLite database.
"""
from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
QUERY_FILE = ROOT / "database" / "analysis_queries.sql"


@dataclass
class Query:
    qid: str
    title: str
    concepts: str
    question: str
    explanation: str
    sql: str


def load_queries(path: Path = QUERY_FILE) -> list[Query]:
    """Parse the annotated SQL file into Query objects."""
    text = path.read_text(encoding="utf-8")
    blocks = re.split(r"^-- @query ", text, flags=re.M)[1:]
    queries = []
    for block in blocks:
        lines = block.splitlines()
        qid, title = [s.strip() for s in lines[0].split("|", 1)]
        meta = {"concepts": "", "question": "", "explain": ""}
        sql_lines = []
        for ln in lines[1:]:
            m = re.match(r"-- @(concepts|question|explain) (.*)", ln)
            if m:
                meta[m.group(1)] = m.group(2).strip()
            elif ln.startswith("--"):
                continue
            else:
                sql_lines.append(ln)
        sql = "\n".join(sql_lines).strip()
        queries.append(Query(qid, title, meta["concepts"], meta["question"], meta["explain"], sql))
    return queries


def run_query(conn: sqlite3.Connection, query: Query | str) -> pd.DataFrame:
    sql = query.sql if isinstance(query, Query) else query
    return pd.read_sql_query(sql, conn)


def run_all(conn: sqlite3.Connection) -> dict[str, pd.DataFrame]:
    return {q.qid: run_query(conn, q) for q in load_queries()}


if __name__ == "__main__":
    from database import ensure_db, get_connection
    conn = get_connection(ensure_db())
    for q in load_queries():
        print(f"\n=== {q.qid} | {q.title} ===\n{q.question}")
        print(run_query(conn, q).to_string(index=False))
