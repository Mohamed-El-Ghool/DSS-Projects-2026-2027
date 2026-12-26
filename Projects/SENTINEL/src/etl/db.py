"""Database access. SQL Server in production (pyodbc), SQLite by default so the project runs anywhere."""
from __future__ import annotations

from functools import lru_cache

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from src.config import DATABASE_URL


@lru_cache(maxsize=4)
def get_engine(url: str | None = None) -> Engine:
    url = url or DATABASE_URL
    kwargs = {"fast_executemany": True} if url.startswith("mssql") else {}
    return create_engine(url, future=True, **kwargs)


def read_sql(sql: str, params: dict | None = None, engine: Engine | None = None) -> pd.DataFrame:
    eng = engine or get_engine()
    with eng.connect() as con:
        return pd.read_sql(text(sql), con, params=params or {})


def execute(sql: str, params: dict | None = None, engine: Engine | None = None) -> None:
    eng = engine or get_engine()
    with eng.begin() as con:
        con.execute(text(sql), params or {})


def is_ready(engine: Engine | None = None) -> bool:
    try:
        return int(read_sql("SELECT COUNT(*) AS n FROM FactHourlyDemand", engine=engine)["n"].iloc[0]) > 0
    except Exception:
        return False
