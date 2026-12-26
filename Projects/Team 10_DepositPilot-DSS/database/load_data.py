"""
database/load_data.py
=====================
Loads the UCI Bank Marketing dataset into a local DuckDB database.

What it does
------------
1. Finds the CSV (dataset/bank-additional-full.csv). If it is missing it
   downloads https://archive.ics.uci.edu/static/public/222/bank+marketing.zip
   and unpacks the nested bank-additional.zip.
2. Cleans and enriches the data:
     - renames the reserved column `default` to `default_flag`
     - adds converted (1/0), age_band, job_class, month_num, quarter
     - keeps 'unknown' as an explicit category (the dataset has no NULLs,
       'unknown' is a real answer category, so we do not delete those rows)
3. Builds the `macro` table by aggregating the economic indicators per month.
4. Creates both tables from database/schema.sql and inserts the rows.

Usage
-----
    python database/load_data.py
    python database/load_data.py --csv /path/to/bank-additional-full.csv
"""

from __future__ import annotations

import argparse
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

import duckdb
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = PROJECT_ROOT / "database" / "bank_dss.duckdb"
DEFAULT_CSV = PROJECT_ROOT / "dataset" / "bank-additional-full.csv"
SCHEMA = PROJECT_ROOT / "database" / "schema.sql"
UCI_ZIP = "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"

MONTH_ORDER = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
QUARTER = {"jan": "Q1", "feb": "Q1", "mar": "Q1", "apr": "Q2", "may": "Q2",
           "jun": "Q2", "jul": "Q3", "aug": "Q3", "sep": "Q3", "oct": "Q4",
           "nov": "Q4", "dec": "Q4"}
JOB_CLASS = {
    "admin.": "white-collar", "management": "white-collar", "technician": "white-collar",
    "blue-collar": "blue-collar", "services": "blue-collar", "housemaid": "blue-collar",
    "self-employed": "self-employed", "entrepreneur": "self-employed",
    "student": "non-working", "retired": "non-working", "unemployed": "non-working",
    "unknown": "unknown",
}
AGE_BINS = [0, 25, 35, 45, 55, 65, 200]
AGE_LABELS = ["18-25", "26-35", "36-45", "46-55", "56-65", "66+"]


def download_csv(dest: Path) -> Path:
    """Download the UCI zip and extract bank-additional-full.csv."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"[download] {UCI_ZIP}")
    with urllib.request.urlopen(UCI_ZIP, timeout=120) as resp:
        outer = zipfile.ZipFile(io.BytesIO(resp.read()))
    with outer.open("bank-additional.zip") as nested:
        inner = zipfile.ZipFile(io.BytesIO(nested.read()))
    with inner.open("bank-additional/bank-additional-full.csv") as fh:
        dest.write_bytes(fh.read())
    print(f"[download] saved {dest} ({dest.stat().st_size:,} bytes)")
    return dest


def read_and_clean(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path, sep=";")
    df.columns = [c.strip() for c in df.columns]
    df = df.rename(columns={
        "default": "default_flag",
        "campaign": "attempts",
        "y": "subscribed",
        "emp.var.rate": "emp_var_rate",
        "cons.price.idx": "cons_price_idx",
        "cons.conf.idx": "cons_conf_idx",
        "nr.employed": "nr_employed",
    })

    # strip the quotes that wrap some values in the raw file
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str).str.strip().str.strip('"')

    df.insert(0, "call_id", range(1, len(df) + 1))
    df["converted"] = (df["subscribed"] == "yes").astype(int)
    df["month"] = df["month"].str.lower()
    df["month_num"] = df["month"].map(MONTH_ORDER)
    df["quarter"] = df["month"].map(QUARTER)
    df["job_class"] = df["job"].map(JOB_CLASS).fillna("other")
    df["age_band"] = pd.cut(df["age"], AGE_BINS, labels=AGE_LABELS,
                            right=True, include_lowest=True).astype(str)

    numeric = ["emp_var_rate", "cons_price_idx", "cons_conf_idx",
               "euribor3m", "nr_employed"]
    df[numeric] = df[numeric].astype(float)

    # data quality checks we want to fail loudly on
    assert len(df) == 41188, f"unexpected row count: {len(df)}"
    assert df[["job", "education", "contact", "month", "subscribed"]].notna().all().all()
    assert set(df["subscribed"].unique()) == {"yes", "no"}
    return df


def economic_state(avg_euribor: float) -> str:
    """Classify a month's deposit environment from the average 3-month Euribor.

    Low Euribor -> deposits are relatively attractive -> favourable.
    High Euribor -> customers can get better returns elsewhere -> unfavourable.
    Thresholds are documented in the report (2.0 and 4.5).
    """
    if avg_euribor < 2.0:
        return "favourable"
    if avg_euribor < 4.5:
        return "neutral"
    return "unfavourable"


def build_macro(df: pd.DataFrame) -> pd.DataFrame:
    macro = (
        df.groupby("month", as_index=False)
        .agg(
            month_num=("month_num", "first"),
            quarter=("quarter", "first"),
            avg_euribor3m=("euribor3m", "mean"),
            avg_emp_var_rate=("emp_var_rate", "mean"),
            avg_cons_price_idx=("cons_price_idx", "mean"),
            avg_cons_conf_idx=("cons_conf_idx", "mean"),
            avg_nr_employed=("nr_employed", "mean"),
            n_calls=("call_id", "size"),
            conversion_rate=("converted", "mean"),
        )
        .sort_values("month_num")
    )
    macro["economic_state"] = macro["avg_euribor3m"].map(economic_state)
    for col in ["avg_euribor3m", "avg_emp_var_rate", "avg_cons_price_idx",
                "avg_cons_conf_idx", "avg_nr_employed", "conversion_rate"]:
        macro[col] = macro[col].round(4)
    return macro


CAMPAIGN_COLS = [
    "call_id", "age", "age_band", "job", "job_class", "marital", "education",
    "default_flag", "housing", "loan", "contact", "month", "month_num",
    "quarter", "day_of_week", "duration", "attempts", "pdays", "previous",
    "poutcome", "emp_var_rate", "cons_price_idx", "cons_conf_idx",
    "euribor3m", "nr_employed", "subscribed", "converted",
]
MACRO_COLS = [
    "month", "month_num", "quarter", "avg_euribor3m", "avg_emp_var_rate",
    "avg_cons_price_idx", "avg_cons_conf_idx", "avg_nr_employed", "n_calls",
    "conversion_rate", "economic_state",
]


def load(db_path: Path, csv_path: Path) -> None:
    if not csv_path.exists():
        download_csv(csv_path)

    print(f"[read] {csv_path}")
    df = read_and_clean(csv_path)
    macro = build_macro(df)

    if db_path.exists():
        db_path.unlink()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))
    con.execute(SCHEMA.read_text(encoding="utf-8"))

    con.register("campaign_df", df[CAMPAIGN_COLS])
    con.register("macro_df", macro[MACRO_COLS])
    con.execute(f"INSERT INTO macro SELECT {', '.join(MACRO_COLS)} FROM macro_df")
    con.execute(f"INSERT INTO campaign SELECT {', '.join(CAMPAIGN_COLS)} FROM campaign_df")

    n_campaign = con.execute("SELECT COUNT(*) FROM campaign").fetchone()[0]
    n_macro = con.execute("SELECT COUNT(*) FROM macro").fetchone()[0]
    conv = con.execute("SELECT AVG(converted) FROM campaign").fetchone()[0]
    orphan = con.execute("""
        SELECT COUNT(*) FROM campaign c
        LEFT JOIN macro m ON c.month = m.month
        WHERE m.month IS NULL
    """).fetchone()[0]
    con.close()

    print(f"[db] {db_path}")
    print(f"[db] campaign rows : {n_campaign:,}")
    print(f"[db] macro rows    : {n_macro}")
    print(f"[db] conversion    : {conv:.4%}")
    print(f"[db] calls with no matching macro month: {orphan}")
    if n_campaign != 41188 or orphan:
        sys.exit("load failed: unexpected counts")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    ap.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = ap.parse_args()
    load(args.db, args.csv)


if __name__ == "__main__":
    main()
