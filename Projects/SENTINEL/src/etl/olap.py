"""Loads named queries from database/olap_queries.sql and runs them on the warehouse."""
from __future__ import annotations

import re
from functools import lru_cache

import pandas as pd

from src.config import DATABASE_DIR
from src.etl.db import get_engine, read_sql


@lru_cache(maxsize=1)
def load_queries() -> dict[str, str]:
    text_ = (DATABASE_DIR / "olap_queries.sql").read_text()
    out: dict[str, str] = {}
    for block in re.split(r"^-- name:\s*", text_, flags=re.M)[1:]:
        name, _, body = block.partition("\n")
        out[name.strip()] = body.strip().rstrip(";")
    return out


def run(name: str, params: dict | None = None, engine=None) -> pd.DataFrame:
    q = load_queries()
    if name not in q:
        raise KeyError(f"Unknown OLAP query '{name}'. Available: {sorted(q)}")
    sql = q[name]
    if (engine or get_engine()).dialect.name == "mssql":
        sql = _to_tsql(sql)
    return read_sql(sql, params, engine)


def _to_tsql(sql: str) -> str:
    """SQLite 'LIMIT n' -> SQL Server 'SELECT TOP n' for the one query that uses LIMIT."""
    m = re.search(r"\s+LIMIT\s+(\d+)\s*$", sql)
    if m:
        sql = sql[: m.start()]
        sql = re.sub(r"^SELECT\b", f"SELECT TOP {m.group(1)}", sql, count=1)
    return sql


def date_key(iso: str) -> int:
    return int(iso.replace("-", ""))
