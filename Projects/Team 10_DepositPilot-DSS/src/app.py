"""
src/app.py
==========
Decision Support Interface for the project
"Bank Telemarketing Campaign Targeting Decision".

Run:
    streamlit run src/app.py

The app reads database/bank_dss.duckdb (built by database/load_data.py) and gives
the campaign manager six views:
    1. Overview        - business KPIs, response by month / channel / job
    2. Segments        - compare the three alternatives on the real data
    3. OLAP            - roll-up, drill-down, slice and dice on the filtered cube
    4. Decision model  - payoff matrix + Maximin / Maximax / Minimax Regret / EMV
    5. Sensitivity     - what the recommendation becomes as the economy moves
"""

from __future__ import annotations

import sys
from pathlib import Path

import altair as alt
import duckdb
import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import payoff  # noqa: E402

DB_PATH = PROJECT_ROOT / "database" / "bank_dss.duckdb"

st.set_page_config(
    page_title="Bank Telemarketing - Targeting Decision",
    page_icon="🏦",
    layout="wide",
)


# ----------------------------------------------------------------------
# data access
# ----------------------------------------------------------------------
@st.cache_data(show_spinner="Loading campaign data ...")
def load_tables(db_path: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    con = duckdb.connect(db_path, read_only=True)
    campaign = con.execute("SELECT * FROM campaign").fetch_df()
    macro = con.execute("SELECT * FROM macro ORDER BY month_num").fetch_df()
    con.close()
    return campaign, macro


@st.cache_data(show_spinner=False)
def query(db_path: str, sql: str) -> pd.DataFrame:
    con = duckdb.connect(db_path, read_only=True)
    try:
        return con.execute(sql).fetch_df()
    finally:
        con.close()


def pct(x: float) -> str:
    return f"{x * 100:.2f}%"


# ----------------------------------------------------------------------
# page
# ----------------------------------------------------------------------
if not DB_PATH.exists():
    st.error(
        "Database not found at `database/bank_dss.duckdb`.\n\n"
        "Build it first:\n\n```\npython database/load_data.py\n```"
    )
    st.stop()

campaign, macro = load_tables(str(DB_PATH))

st.title("Bank Telemarketing Campaign Targeting Decision")
st.caption(
    "Decision Support System for a Portuguese bank's term-deposit campaign - "
    f"{len(campaign):,} historical calls, {campaign['converted'].mean():.2%} conversion."
)

# ---------------------------- sidebar filters -------------------------
st.sidebar.header("Filters")

month_labels = {m: f"{m} ({n:,} calls)"
                for m, n in campaign.groupby("month").size().sort_index().items()}
month_order = macro["month"].tolist()
months = st.sidebar.multiselect(
    "Month", options=month_order,
    default=month_order, format_func=lambda m: month_labels.get(m, m),
)

jobs = sorted(campaign["job"].unique())
job_sel = st.sidebar.multiselect("Job", options=jobs, default=jobs)

contacts = sorted(campaign["contact"].unique())
contact_sel = st.sidebar.multiselect("Contact channel", options=contacts,
                                     default=contacts)

poutcomes = sorted(campaign["poutcome"].unique())
poutcome_sel = st.sidebar.multiselect("Previous campaign outcome",
                                      options=poutcomes, default=poutcomes)

max_attempts = int(campaign["attempts"].max())
attempt_cap = st.sidebar.slider("Max attempts per customer", 1, max_attempts,
                                max_attempts)

mask = (
    campaign["month"].isin(months)
    & campaign["job"].isin(job_sel)
    & campaign["contact"].isin(contact_sel)
    & campaign["poutcome"].isin(poutcome_sel)
    & (campaign["attempts"] <= attempt_cap)
)
df = campaign[mask].copy()

if df.empty:
    st.warning("No calls match these filters. Widen the selection.")
    st.stop()

st.sidebar.markdown("---")
st.sidebar.metric("Customers in view", f"{len(df):,}")
st.sidebar.caption(
    f"{len(df) / len(campaign):.1%} of the {len(campaign):,} historical calls."
)

# ---------------------------- KPIs ------------------------------------
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Customers targeted", f"{len(df):,}")
k2.metric("Subscriptions", f"{int(df['converted'].sum()):,}")
k3.metric("Conversion rate", pct(df["converted"].mean()),
          delta=f"{(df['converted'].mean() - campaign['converted'].mean()) * 100:+.2f} pts vs all data")
k4.metric("Avg. call duration", f"{df['duration'].mean():.0f} s")
k5.metric("Avg. attempts / customer", f"{df['attempts'].mean():.2f}")

tab_overview, tab_segments, tab_olap, tab_decision, tab_sens, tab_data = st.tabs(
    ["Overview", "Segments & alternatives", "OLAP", "Decision model",
     "Sensitivity", "Data & method"]
)

# ======================================================================
# 1. OVERVIEW
# ======================================================================
with tab_overview:
    left, right = st.columns(2)

    with left:
        st.subheader("Response rate by month")
        by_month = (
            df.groupby(["month_num", "month"], as_index=False)
            .agg(calls=("converted", "size"), conversion=("converted", "mean"))
            .sort_values("month_num")
        )
        by_month["conversion_pct"] = by_month["conversion"] * 100
        month_chart = (
            alt.Chart(by_month)
            .mark_bar(color="#1f4e79")
            .encode(
                x=alt.X("month:N", sort=month_order, title=None,
                        axis=alt.Axis(labelAngle=0)),
                y=alt.Y("conversion_pct:Q", title="conversion %"),
                tooltip=["month", "calls", "conversion_pct"],
            )
            .properties(height=320, width="container")
        )
        st.altair_chart(month_chart)
        st.caption("Bar height = share of calls in that month that ended in a "
                   "subscription. Early-year months convert far better.")

        st.subheader("Economic environment (macro table)")
        macro_view = macro[macro["month"].isin(months)][
            ["month", "quarter", "avg_euribor3m", "avg_emp_var_rate",
             "economic_state", "n_calls", "conversion_rate"]
        ].copy()
        macro_view["conversion_rate"] = (macro_view["conversion_rate"] * 100).round(2)
        st.dataframe(macro_view, width="stretch", hide_index=True)

    with right:
        st.subheader("Conversion by job (only jobs with > 1,000 calls)")
        by_job = (
            df.groupby("job", as_index=False)
            .agg(calls=("converted", "size"), conversion=("converted", "mean"))
        )
        by_job = by_job[by_job["calls"] > 1000].sort_values("conversion",
                                                            ascending=False)
        by_job["conversion_pct"] = (by_job["conversion"] * 100).round(2)
        st.dataframe(
            by_job[["job", "calls", "conversion_pct"]],
            width="stretch", hide_index=True,
            column_config={
                "job": "Job",
                "calls": st.column_config.NumberColumn("Calls", format="%d"),
                "conversion_pct": st.column_config.ProgressColumn(
                    "Conversion %", min_value=0, max_value=35, format="%.2f"),
            },
        )

        st.subheader("Contact channel")
        by_contact = (
            df.groupby("contact", as_index=False)
            .agg(calls=("converted", "size"), conversion=("converted", "mean"),
                 avg_attempts=("attempts", "mean"))
        )
        by_contact["conversion_pct"] = (by_contact["conversion"] * 100).round(2)
        by_contact["avg_attempts"] = by_contact["avg_attempts"].round(2)
        st.dataframe(by_contact[["contact", "calls", "conversion_pct", "avg_attempts"]],
                     width="stretch", hide_index=True)

        st.subheader("Attempts vs. success")
        buckets = pd.cut(df["attempts"], [0, 1, 2, 3, 5, 100],
                         labels=["1", "2", "3", "4-5", "6+"])
        by_attempt = (
            df.assign(bucket=buckets)
            .groupby("bucket", observed=True, as_index=False)
            .agg(calls=("converted", "size"), conversion=("converted", "mean"))
        )
        by_attempt["conversion_pct"] = (by_attempt["conversion"] * 100).round(2)
        st.bar_chart(by_attempt, x="bucket", y="conversion_pct", height=240,
                     color="#a33")
        st.caption("More attempts per customer go with a lower response rate - "
                   "the cost side of the decision.")

# ======================================================================
# 2. SEGMENTS
# ======================================================================
with tab_segments:
    st.subheader("The three alternatives measured on the current selection")

    seg = {
        "A1": df,
        "A2": df[df["poutcome"].eq("success") | df["job"].isin(["student", "retired"])],
        "A3": df[df["contact"].eq("cellular") & df["attempts"].le(2)],
    }
    rows = []
    for key, part in seg.items():
        n = len(part)
        conv = part["converted"].mean() if n else float("nan")
        att = part["attempts"].mean() if n else float("nan")
        # cost of contacting this many customers, and the margin if the measured
        # response rate repeated at this scale
        cost = n * att * payoff.COST_PER_CALL
        margin = n * conv * payoff.MARGIN_PER_CONVERSION
        rows.append({
            "Alternative": payoff.ALTERNATIVES[key]["short"],
            "Customers": n,
            "Response %": conv * 100,
            "Attempts": att,
            "Contact cost €": cost,
            "Net profit €": margin - cost,
            "Net / 1,000 (k€)": ((margin - cost) / n) if n else float("nan"),
        })
    seg_df = pd.DataFrame(rows)
    st.dataframe(
        seg_df, width="stretch", hide_index=True,
        column_config={
            "Alternative": st.column_config.TextColumn(width="medium"),
            "Customers": st.column_config.NumberColumn(format="%d"),
            "Response %": st.column_config.NumberColumn(format="%.2f%%"),
            "Attempts": st.column_config.NumberColumn(format="%.2f"),
            "Contact cost €": st.column_config.NumberColumn(format="€ %d"),
            "Net profit €": st.column_config.NumberColumn(format="€ %d"),
            "Net / 1,000 (k€)": st.column_config.NumberColumn(format="%.1f"),
        },
    )
    st.caption(
        "Measured on historical calls, with €150 annual margin per converted "
        "deposit and €4 per call attempt. These are in-sample rates: they show "
        "the ordering of the alternatives, not a forecast (see the Decision tab)."
    )

    st.subheader("Job class x previous outcome")
    cross = df.pivot_table(index="job_class", columns="poutcome",
                           values="converted", aggfunc="mean")
    cross = (cross * 100).round(2)
    cross["calls"] = df.groupby("job_class").size()
    st.dataframe(cross, width="stretch")

    st.subheader("Age band")
    age = (df.groupby("age_band", as_index=False)
             .agg(calls=("converted", "size"), conversion=("converted", "mean")))
    age["conversion_pct"] = (age["conversion"] * 100).round(2)
    st.dataframe(age[["age_band", "calls", "conversion_pct"]].rename(
        columns={"age_band": "Age band", "calls": "Calls",
                 "conversion_pct": "Conversion %"}),
        width="stretch", hide_index=True)

# ======================================================================
# 3. OLAP
# ======================================================================
with tab_olap:
    st.subheader("OLAP on the filtered cube")
    st.caption("Each block runs live SQL over the current filter selection.")

    con = duckdb.connect(":memory:")
    con.register("campaign", df)
    try:
        st.markdown("**Roll-up: month → quarter → all**")
        rollup = con.execute("""
            SELECT
                CASE WHEN GROUPING(quarter) = 1 THEN 'ALL' ELSE quarter END AS quarter,
                CASE WHEN GROUPING(month)   = 1 THEN 'ALL' ELSE month   END AS month,
                COUNT(*) AS calls,
                ROUND(AVG(converted) * 100, 2) AS conversion_pct,
                GROUPING(quarter, month) AS level
            FROM campaign
            GROUP BY ROLLUP (quarter, month)
            ORDER BY level DESC, quarter, month
        """).fetch_df()
        st.dataframe(rollup, width="stretch", hide_index=True, height=300)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Drill-down: job class → job**")
            drill = con.execute("""
                SELECT job_class, job, COUNT(*) AS calls,
                       ROUND(AVG(converted) * 100, 2) AS conversion_pct
                FROM campaign
                GROUP BY job_class, job
                ORDER BY job_class, conversion_pct DESC
            """).fetch_df()
            st.dataframe(drill, width="stretch", hide_index=True, height=320)

        with col2:
            st.markdown("**Drill-down: job → education (students & retirees)**")
            drill2 = con.execute("""
                SELECT job, education, COUNT(*) AS calls,
                       ROUND(AVG(converted) * 100, 2) AS conversion_pct
                FROM campaign
                WHERE job IN ('student', 'retired')
                GROUP BY job, education
                HAVING COUNT(*) >= 30
                ORDER BY job, conversion_pct DESC
            """).fetch_df()
            st.dataframe(drill2, width="stretch", hide_index=True, height=320)

        col3, col4 = st.columns(2)
        with col3:
            st.markdown("**Slice: contact = cellular**")
            slice_df = con.execute("""
                SELECT job_class, COUNT(*) AS calls,
                       ROUND(AVG(converted) * 100, 2) AS conversion_pct
                FROM campaign
                WHERE contact = 'cellular'
                GROUP BY job_class
                ORDER BY conversion_pct DESC
            """).fetch_df()
            st.dataframe(slice_df, width="stretch", hide_index=True)

        with col4:
            st.markdown("**Dice: months × previous outcome**")
            dice_df = con.execute("""
                SELECT month, poutcome, COUNT(*) AS calls,
                       ROUND(AVG(converted) * 100, 2) AS conversion_pct
                FROM campaign
                WHERE month IN ('mar', 'sep', 'oct')
                  AND poutcome = 'success'
                GROUP BY month, poutcome
                ORDER BY conversion_pct DESC
            """).fetch_df()
            st.dataframe(dice_df, width="stretch", hide_index=True)
    finally:
        con.close()

# ======================================================================
# 4. DECISION MODEL
# ======================================================================
with tab_decision:
    res = payoff.criteria()

    st.subheader("Payoff matrix")
    st.caption("Expected annual net profit, thousands of euros per 1,000 "
               "customers targeted.")

    matrix_df = pd.DataFrame(
        {payoff.STATES[s]["en"]: [res["matrix"][a][s] for a in payoff.ALTERNATIVES]
         for s in payoff.STATE_ORDER},
        index=[payoff.ALTERNATIVES[a]["en"] for a in payoff.ALTERNATIVES],
    )
    st.dataframe(matrix_df, width="stretch")

    st.subheader("Why these numbers")
    st.latex(r"\text{profit} = 150 \times \text{conversion rate} - 4 \times \text{attempts}")
    derivation = payoff.payoff_from_assumptions()
    der_rows = []
    for a in payoff.ALTERNATIVES:
        for s in payoff.STATE_ORDER:
            d = derivation[a][s]
            der_rows.append({
                "Alternative": a,
                "State": payoff.STATES[s]["en"].split(" (")[0],
                "Assumed conversion %": d["conversion"] * 100,
                "Attempts": payoff.ATTEMPTS[a],
                "Margin (EUR)": payoff.MARGIN_PER_CONVERSION * d["conversion"] * 1000,
                "Call cost (EUR)": payoff.COST_PER_CALL * payoff.ATTEMPTS[a] * 1000,
                "Profit (k EUR)": d["raw"],
                "Rounded payoff": d["payoff"],
                "Measured rate % (all data)": payoff.MEASURED_CONVERSION[a] * 100,
            })
    st.dataframe(
        pd.DataFrame(der_rows), width="stretch", hide_index=True,
        column_config={
            "Assumed conversion %": st.column_config.NumberColumn(format="%.1f%%"),
            "Attempts": st.column_config.NumberColumn(format="%.2f"),
            "Margin (EUR)": st.column_config.NumberColumn(format="€ %d"),
            "Call cost (EUR)": st.column_config.NumberColumn(format="€ %d"),
            "Profit (k EUR)": st.column_config.NumberColumn(format="%.2f"),
            "Measured rate % (all data)": st.column_config.NumberColumn(format="%.2f%%"),
        },
    )
    st.caption("The assumed rates are lower than the measured ones on purpose: "
               "a segment picked on the same data that measures it looks better "
               "than it will perform in the next campaign.")

    st.subheader("The four criteria")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Maximin (pessimist)", res["maximin"],
              delta=f"worst case {res['row_min'][res['maximin']]}", delta_color="off")
    c2.metric("Maximax (optimist)", res["maximax"],
              delta=f"best case {res['row_max'][res['maximax']]}", delta_color="off")
    c3.metric("Minimax regret", res["minimax_regret"],
              delta=f"max regret {res['max_regret'][res['minimax_regret']]}",
              delta_color="off")
    c4.metric("EMV (0.3 / 0.4 / 0.3)", res["best_emv"],
              delta=f"{res['emv'][res['best_emv']]:.1f} k EUR", delta_color="off")

    crit_df = pd.DataFrame({
        "Criterion": ["Maximin", "Maximax", "Minimax regret", "EMV (0.3/0.4/0.3)"],
        "Question it answers": [
            "Best of the worst outcomes",
            "Best of the best outcomes",
            "Smallest worst-case regret",
            "Highest probability-weighted profit",
        ],
        "A1": [res["row_min"]["A1"], res["row_max"]["A1"],
               res["max_regret"]["A1"], res["emv"]["A1"]],
        "A2": [res["row_min"]["A2"], res["row_max"]["A2"],
               res["max_regret"]["A2"], res["emv"]["A2"]],
        "A3": [res["row_min"]["A3"], res["row_max"]["A3"],
               res["max_regret"]["A3"], res["emv"]["A3"]],
        "Chosen": [res["maximin"], res["maximax"], res["minimax_regret"],
                   res["best_emv"]],
    })
    st.dataframe(crit_df, width="stretch", hide_index=True)
    st.caption("Maximin and Maximax columns show the best and worst payoff of "
               "each alternative; Minimax shows the maximum regret; EMV shows the "
               "expected value.")

    st.subheader("Regret matrix")
    regret_df = pd.DataFrame(
        {payoff.STATES[s]["en"]: [res["regret"][a][s] for a in payoff.ALTERNATIVES]
         for s in payoff.STATE_ORDER},
        index=[f"{a} - max regret {res['max_regret'][a]}"
               for a in payoff.ALTERNATIVES],
    )
    st.dataframe(regret_df, width="stretch")

    st.success(
        f"Recommended decision: **{payoff.ALTERNATIVES[res['best_emv']]['en']}** "
        f"- wins on EMV ({res['emv'][res['best_emv']]:.1f} k EUR per 1,000 "
        f"customers), on Maximax and on Minimax regret. A3 is the fallback if the "
        f"bank refuses to take any risk at all (Maximin)."
    )

# ======================================================================
# 5. SENSITIVITY
# ======================================================================
with tab_sens:
    st.subheader("What if the economy moves?")
    st.caption("Set how likely each state of nature is. The four criteria "
               "recompute immediately.")

    p_fav = st.slider("P(favourable)", 0.0, 1.0, 0.30, 0.05)
    p_neu = st.slider("P(neutral)", 0.0, 1.0, 0.40, 0.05)
    if p_fav + p_neu > 1.0:
        st.warning("P(favourable) + P(neutral) must be at most 1.0.")
        st.stop()
    p_unf = round(1.0 - p_fav - p_neu, 4)
    st.write(f"P(unfavourable) = **{p_unf:.2f}**")

    probs = {"favourable": p_fav, "neutral": p_neu, "unfavourable": p_unf}
    sres = payoff.criteria(probs)

    s1, s2, s3 = st.columns(3)
    for col, alt in zip((s1, s2, s3), payoff.ALTERNATIVES):
        col.metric(alt, f"{sres['emv'][alt]:.2f} k EUR",
                   delta="recommended" if sres["best_emv"] == alt else "",
                   delta_color="normal")

    st.info(f"At these probabilities the best expected decision is "
            f"**{payoff.ALTERNATIVES[sres['best_emv']]['en']}**.")

    curve = pd.DataFrame(payoff.emv_curve(p_neutral=0.40, steps=21))
    st.subheader("EMV of each alternative as P(favourable) changes")
    st.caption("P(neutral) is held at 0.40 in this chart.")
    st.line_chart(curve.set_index("p_favourable")[["A1", "A2", "A3"]], height=340)

    ranges = payoff.indifference_points(0.40)
    st.write("Ranges of P(favourable) where each alternative has the highest EMV "
             "(P(neutral) = 0.40):")
    st.dataframe(
        pd.DataFrame([{"Alternative": a,
                       "wins from": f"{v[0]:.2f}",
                       "wins to": f"{v[1]:.2f}"} for a, v in ranges.items()]),
        width="stretch", hide_index=True,
    )

# ======================================================================
# 6. DATA & METHOD
# ======================================================================
with tab_data:
    st.subheader("Database")
    st.markdown(
        "- `campaign` - one row per call (41,188 rows), the customer and call facts\n"
        "- `macro` - one row per month (10 rows), the economic environment\n"
        "- joined on `campaign.month = macro.month`"
    )
    st.dataframe(campaign.head(20), width="stretch", hide_index=True)

    st.subheader("Row counts")
    counts = query(str(DB_PATH), """
        SELECT 'campaign' AS table_name, COUNT(*) AS rows FROM campaign
        UNION ALL
        SELECT 'macro', COUNT(*) FROM macro
    """)
    st.dataframe(counts, width="stretch", hide_index=True)

    st.subheader("Method and assumptions")
    st.markdown(
        f"""
- **Data**: UCI Bank Marketing (`bank-additional-full.csv`), 41,188 calls,
  21 columns, no missing values, collected 2008-2010.
- **Alternatives**: A1 call everyone; A2 past subscribers + students + retirees;
  A3 mobile channel only, at most two attempts.
- **States of nature**: favourable / neutral / unfavourable deposit environment,
  read from the average 3-month Euribor of each month in the data.
- **Payoff**: {payoff.MARGIN_PER_CONVERSION:.0f} EUR annual margin per converted
  deposit, {payoff.COST_PER_CALL:.0f} EUR per call attempt, profit per 1,000
  customers in thousands of euros.
- **Criteria**: Maximin, Maximax, Minimax Regret, EMV at
  {', '.join(f'{k} {v:.2f}' for k, v in payoff.BASE_PROBABILITIES.items())}.
        """
    )
    with st.expander("The SQL analysis (database/queries.sql)"):
        st.code((PROJECT_ROOT / "database" / "queries.sql").read_text(encoding="utf-8"),
                language="sql")
