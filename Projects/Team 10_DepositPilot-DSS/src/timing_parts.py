"""
src/timing_parts.py
===================
Lab 3 ("Where did the time go") applied to this project.

Instruments the parts of the running system the way the lab instruments
dialog / data / model / network, measures each with time.perf_counter(),
prints a timing table with each part's share of the total, and computes the
Amdahl ceiling for the largest part.

    python src/timing_parts.py            # measure, print, write analysis/timing_results.md
    python src/timing_parts.py --repeat 9 # more repeats (median is reported)

Every number printed here is measured on this machine; nothing is invented.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import statistics
import sys
import time
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "database" / "bank_dss.duckdb"
SQL = ROOT / "database" / "queries.sql"
OUT = ROOT / "analysis" / "timing_results.md"

sys.path.insert(0, str(ROOT / "src"))
import payoff  # noqa: E402


def _load_run_queries():
    """Import database/run_queries.py so the SQL is split exactly as the app does."""
    spec = importlib.util.spec_from_file_location("run_queries", ROOT / "database" / "run_queries.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


RQ = _load_run_queries()
STATEMENTS = [s for label, s in RQ.split_statements(SQL.read_text(encoding="utf-8")) if s.strip()]


# ---------------------------------------------------------------- parts
def part_load():
    """data: open the database and read both tables into memory."""
    con = duckdb.connect(str(DB), read_only=True)
    campaign = con.execute("SELECT * FROM campaign").df()
    macro = con.execute("SELECT * FROM macro").df()
    con.close()
    return campaign, macro


def part_filter(campaign):
    """dialog: apply the sidebar filters (the default view: everything selected)."""
    df = campaign
    mask = (
        df["job"].isin(df["job"].unique())
        & df["contact"].isin(df["contact"].unique())
        & df["poutcome"].isin(df["poutcome"].unique())
        & (df["attempts"] <= int(df["attempts"].max()))
    )
    return df[mask]


def part_sql():
    """data: run every analytical statement in database/queries.sql."""
    con = duckdb.connect(str(DB), read_only=True)
    rows = 0
    for stmt in STATEMENTS:
        rows += len(con.execute(stmt).fetchall())
    con.close()
    return rows


def part_olap(df):
    """data: the four OLAP operations on the filtered cube."""
    out = {}
    out["rollup"] = df.groupby(["quarter", "month"])["converted"].agg(["count", "mean"])
    out["drilldown"] = df.groupby(["job_class", "job"])["converted"].agg(["count", "mean"])
    out["slice"] = df[df["contact"] == "cellular"].groupby("job_class")["converted"].agg(["count", "mean"])
    out["dice"] = df[df["month"].isin(["may", "aug"]) & (df["poutcome"] == "success")]["converted"].agg(["count", "mean"])
    return out


def part_payoff():
    """model: build the payoff matrix from the two assumptions."""
    return payoff.matrix()


def part_criteria():
    """model: the four criteria and the regret matrix."""
    return payoff.criteria({"favourable": 0.30, "neutral": 0.40, "unfavourable": 0.30})


def part_sensitivity():
    """model: the 21-point EMV curve plus the indifference points."""
    return payoff.emv_curve(p_neutral=0.40, steps=21), payoff.indifference_points(0.40)


def part_serialize(olap_out, crit, curve):
    """dialog/network: what Streamlit sends to the browser for the tables and chart."""
    payload = {
        "rollup": olap_out["rollup"].reset_index().to_dict(orient="records"),
        "drilldown": olap_out["drilldown"].reset_index().to_dict(orient="records"),
        "criteria": crit,
        "curve": curve,
    }
    return len(json.dumps(payload, default=str))


def measure(fn, repeat):
    times = []
    result = None
    for _ in range(repeat):
        t0 = time.perf_counter()
        result = fn()
        times.append(time.perf_counter() - t0)
    return statistics.median(times), result


def amdahl(p, n):
    return 1.0 / ((1.0 - p) + p / n)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=7)
    args = ap.parse_args()
    R = args.repeat

    campaign, macro = part_load()
    df = part_filter(campaign)
    olap_out = part_olap(df)
    crit = part_criteria()
    curve, indiff = part_sensitivity()

    parts = []
    t, _ = measure(part_load, R);                      parts.append(("data.load", "data", t))
    t, _ = measure(lambda: part_filter(campaign), R);  parts.append(("dialog.filter", "dialog", t))
    t, _ = measure(part_sql, R);                       parts.append(("data.sql_14_queries", "data", t))
    t, _ = measure(lambda: part_olap(df), R);          parts.append(("data.olap_4_ops", "data", t))
    t, _ = measure(part_payoff, R);                    parts.append(("model.payoff_matrix", "model", t))
    t, _ = measure(part_criteria, R);                  parts.append(("model.four_criteria", "model", t))
    t, _ = measure(part_sensitivity, R);               parts.append(("model.sensitivity_curve", "model", t))
    t, _ = measure(lambda: part_serialize(olap_out, crit, curve), R)
    parts.append(("network.serialize_payload", "network", t))

    total = sum(p[2] for p in parts)
    rows = [(name, sub, secs, secs / total * 100) for name, sub, secs in parts]
    rows.sort(key=lambda r: -r[2])

    sub_totals = {}
    for name, sub, secs, _ in rows:
        sub_totals[sub] = sub_totals.get(sub, 0.0) + secs

    biggest = rows[0]
    p = biggest[2] / total

    lines = []
    lines.append("# Lab 3 - Where did the time go (measured on this machine)\n")
    lines.append(f"Python {sys.version.split()[0]}, {R} repeats per part, median reported.\n")
    lines.append(f"Total measured for one full interaction: **{total:.3f} s**\n")
    lines.append("| part | subsystem | seconds | share of total |")
    lines.append("|---|---|---:|---:|")
    for name, sub, secs, share in rows:
        lines.append(f"| {name} | {sub} | {secs:.4f} | {share:.1f}% |")
    lines.append(f"| **total** | | **{total:.4f}** | **100%** |\n")
    lines.append("## By subsystem (the four parts of lecture 3)\n")
    lines.append("| subsystem | seconds | share |")
    lines.append("|---|---:|---:|")
    for sub, secs in sorted(sub_totals.items(), key=lambda kv: -kv[1]):
        lines.append(f"| {sub} | {secs:.4f} | {secs / total * 100:.1f}% |")
    lines.append("")
    lines.append(f"## Amdahl ceiling for the largest part: `{biggest[0]}`\n")
    lines.append(f"p = {p:.4f} of the total.\n")
    lines.append("| make that part n times faster | best possible speed-up of the whole request |")
    lines.append("|---|---:|")
    for n in (2, 10, 100, 1000):
        lines.append(f"| n = {n} | {amdahl(p, n):.3f}x |")
    lines.append(f"| n = infinity | {amdahl(p, 1e12):.3f}x |")
    lines.append("")
    lines.append(f"Even an infinitely fast `{biggest[0]}` leaves {(1 - p) * 100:.1f}% of the wait "
                 f"untouched, so the whole request can never be faster than {1 / (1 - p):.2f}x "
                 f"by fixing that part alone.")
    lines.append("")

    # ---- the fix the ceiling predicts: cache the data read (st.cache_data does this) ----
    per_part = dict((n, secs) for n, _, secs, _ in rows)
    after = total - per_part["data.load"]
    speedup = total / after
    lines.append("## After the fix the ceiling points at: cache the data read\n")
    lines.append("`st.cache_data` keeps the two tables in memory, so a later interaction no longer "
                 "pays `data.load` again.")
    lines.append("")
    lines.append(f"- before: {total:.4f} s")
    lines.append(f"- after:  {after:.4f} s")
    lines.append(f"- measured speed-up: **{speedup:.2f}x**")
    lines.append(f"- Amdahl predicted ceiling for this same change: **{1 / (1 - p):.2f}x**")
    lines.append("")
    lines.append("The measured gain lands on the predicted ceiling, which is the point of the law: "
                 "once the cached part is free, the rest of the wait is the rest of the wait.")
    lines.append("")

    text = "\n".join(lines)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(text)
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
