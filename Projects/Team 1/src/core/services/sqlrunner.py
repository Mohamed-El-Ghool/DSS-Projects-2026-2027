"""Runs explicit, parameterised SQL (SELECT / JOIN / GROUP BY / ROLLUP) and returns rows plus the SQL text for display."""
from datetime import date, datetime
from decimal import Decimal

from django.db import connection


def _literal(v):
    if isinstance(v, (int, float, Decimal)):
        return str(v)
    if isinstance(v, (date, datetime)):
        return "'%s'" % v.isoformat()[:10]
    return "'%s'" % str(v).replace("'", "''")


def run(sql, params=None, title=""):
    params = list(params) if params else None
    with connection.cursor() as cur:
        cur.execute(sql, params)
        columns = [c[0] for c in cur.description]
        rows = []
        for r in cur.fetchall():
            row = {}
            for c, v in zip(columns, r):
                row[c] = float(v) if isinstance(v, Decimal) else v
            rows.append(row)
    shown = sql
    for p in params or []:
        shown = shown.replace("%s", _literal(p), 1)
    return {"title": title, "sql": shown.strip(), "columns": columns, "rows": rows}
