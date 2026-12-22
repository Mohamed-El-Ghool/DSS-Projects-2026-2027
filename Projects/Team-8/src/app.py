"""
Retail Store - Decision Support Dashboard (Streamlit)

Tabs: Overview | SQL Results | OLAP | Decision Analysis | Recommendation
Reads: retail_store.db (SQLite) and queries.sql  (same folder as this file)
Run  : python -m streamlit run app.py
"""
import re
import sqlite3
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Retail Decision Support", page_icon="🛒", layout="wide")

BASE = Path(__file__).parent
DB_DEFAULT = BASE.parent / "database" / "retail_store.db"
QUERIES_FILE = BASE.parent / "database" / "queries.sql"
STATES = ["Low", "Medium", "High"]

# ------------------------------------------------------------------ theme
NAVY, BLUE, TEAL, GREEN, AMBER, RED = "#0B1F3A", "#2563EB", "#0EA5A4", "#16A34A", "#F59E0B", "#DC2626"
MUTED, GRID = "#CBD5E1", "#E2E8F0"
PALETTE = ["#2563EB", "#0EA5A4", "#F59E0B", "#8B5CF6", "#EC4899", "#16A34A", "#64748B", "#EF4444"]

CSS = f"""
<style>
.stApp {{ background: #F4F6FB; color: #0F172A; }}
#MainMenu, footer {{ visibility: hidden; }}
.block-container {{ padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1280px; }}
h1, h2, h3, h4 {{ color: {NAVY}; letter-spacing: -0.01em; }}

/* sidebar */
section[data-testid="stSidebar"] {{ background: linear-gradient(180deg, {NAVY} 0%, #12305A 100%); }}
section[data-testid="stSidebar"] * {{ color: #E2E8F0; }}
section[data-testid="stSidebar"] input {{ color: #0F172A; }}
.side-brand {{ font-size: 1.25rem; font-weight: 700; color: #fff; margin-bottom: .2rem; }}
.side-sub {{ font-size: .8rem; color: #94A3B8; margin-bottom: 1rem; }}
.side-ok {{ background: rgba(22,163,74,.18); border: 1px solid rgba(22,163,74,.5);
           padding: .5rem .75rem; border-radius: 10px; font-size: .85rem; margin: .6rem 0; }}

/* hero */
.hero {{ background: linear-gradient(120deg, {NAVY} 0%, #1D4ED8 60%, #0EA5A4 100%);
        border-radius: 18px; padding: 1.6rem 2rem; color: #fff; margin-bottom: 1.2rem;
        box-shadow: 0 10px 30px rgba(15,23,42,.18); }}
.hero h1 {{ color: #fff; margin: 0; font-size: 2rem; }}
.hero p {{ color: #DBEAFE; margin: .3rem 0 .9rem 0; font-size: 1rem; }}
.pill {{ display: inline-block; background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.25);
        padding: .25rem .8rem; border-radius: 999px; font-size: .8rem; margin-right: .5rem; }}

/* tabs */
.stTabs [data-baseweb="tab-list"] {{ gap: 6px; background: #fff; padding: 6px; border-radius: 14px;
        box-shadow: 0 1px 4px rgba(15,23,42,.08); }}
.stTabs [data-baseweb="tab"] {{ height: 42px; border-radius: 10px; padding: 0 18px; font-weight: 600; color: #475569; }}
.stTabs [aria-selected="true"] {{ background: {BLUE}; color: #fff !important; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none; }}

/* cards */
.card {{ background: #fff; border-radius: 16px; padding: 1.1rem 1.3rem; box-shadow: 0 1px 6px rgba(15,23,42,.07);
        border: 1px solid #EEF2F7; height: 100%; }}
.kpi-label {{ color: #64748B; font-size: .78rem; text-transform: uppercase; letter-spacing: .06em; font-weight: 600; }}
.kpi-value {{ color: {NAVY}; font-size: 1.9rem; font-weight: 800; line-height: 1.25; }}
.kpi-sub {{ color: #64748B; font-size: .82rem; }}
.kpi-icon {{ float: right; font-size: 1.5rem; background: #EFF6FF; border-radius: 12px; padding: .35rem .6rem; }}
.section {{ font-size: 1.05rem; font-weight: 700; color: {NAVY}; margin: 1.2rem 0 .5rem 0;
           padding-left: .7rem; border-left: 4px solid {BLUE}; }}
.note {{ color: #64748B; font-size: .85rem; }}

/* recommendation */
.rec {{ background: linear-gradient(120deg, #065F46 0%, #16A34A 100%); color: #fff; border-radius: 20px;
       padding: 1.8rem 2.2rem; box-shadow: 0 12px 30px rgba(22,163,74,.25); margin-bottom: 1rem; }}
.rec .tag {{ font-size: .8rem; letter-spacing: .15em; color: #BBF7D0; font-weight: 700; }}
.rec .name {{ font-size: 2.6rem; font-weight: 800; line-height: 1.15; }}
.rec .sub {{ color: #DCFCE7; font-size: 1rem; margin-top: .3rem; }}
.crit-name {{ color: #64748B; font-size: .78rem; text-transform: uppercase; letter-spacing: .06em; font-weight: 700; }}
.crit-pick {{ color: {NAVY}; font-size: 1.15rem; font-weight: 800; margin: .25rem 0; }}
.badge-ok {{ background: #DCFCE7; color: #166534; padding: .12rem .55rem; border-radius: 999px; font-size: .72rem; font-weight: 700; }}
.badge-no {{ background: #F1F5F9; color: #64748B; padding: .12rem .55rem; border-radius: 999px; font-size: .72rem; font-weight: 700; }}
.step {{ display: flex; gap: .8rem; align-items: flex-start; margin-bottom: .6rem; }}
.step .dot {{ background: {BLUE}; color: #fff; border-radius: 50%; min-width: 26px; height: 26px; text-align: center;
             font-weight: 700; font-size: .8rem; line-height: 26px; }}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ------------------------------------------------------------- UI helpers
def show_chart(chart):
    try:
        st.altair_chart(chart, width="stretch")
    except TypeError:  # older Streamlit versions
        st.altair_chart(chart, use_container_width=True)


def kpi(col, icon, label, value, sub=""):
    col.markdown(
        f"<div class='card'><span class='kpi-icon'>{icon}</span>"
        f"<div class='kpi-label'>{label}</div><div class='kpi-value'>{value}</div>"
        f"<div class='kpi-sub'>{sub}&nbsp;</div></div>",
        unsafe_allow_html=True,
    )


def section(title):
    st.markdown(f"<div class='section'>{title}</div>", unsafe_allow_html=True)


def to_df(s):
    d = s.rename("value").rename_axis("label").reset_index()
    d["label"] = d["label"].astype(str)
    return d


def bar(s, horizontal=False, color=BLUE, height=300, highlight=None, ordered=False, fmt=",.0f"):
    d = to_df(s)
    tip = [alt.Tooltip("label:N", title=""), alt.Tooltip("value:Q", format=fmt)]
    if highlight is not None:
        col = alt.condition(alt.datum.label == highlight, alt.value(GREEN), alt.value(MUTED))
    else:
        col = alt.value(color)
    if horizontal:
        x = alt.X("value:Q", title=None, axis=alt.Axis(format="~s", gridColor=GRID))
        y = alt.Y("label:N", title=None, sort=None if ordered else "-x")
    else:
        x = alt.X("label:N", title=None, sort=None, axis=alt.Axis(labelAngle=-30))
        y = alt.Y("value:Q", title=None, axis=alt.Axis(format="~s", gridColor=GRID))
    ch = (alt.Chart(d).mark_bar(cornerRadiusEnd=5).encode(x=x, y=y, color=col, tooltip=tip)
          .properties(height=height))
    show_chart(ch)


def line(s, height=300):
    d = to_df(s)
    d["date"] = pd.to_datetime(d["label"], errors="coerce")
    base = alt.Chart(d).encode(
        x=alt.X("date:T", title=None, axis=alt.Axis(format="%b %Y", gridColor=GRID)),
        y=alt.Y("value:Q", title=None, axis=alt.Axis(format="~s", gridColor=GRID)),
        tooltip=[alt.Tooltip("date:T", title="Month", format="%b %Y"), alt.Tooltip("value:Q", format=",.0f")],
    )
    ch = (base.mark_area(opacity=0.15, color=BLUE, line={"color": BLUE, "strokeWidth": 2.5})
          + base.mark_point(color=BLUE, filled=True, size=40)).properties(height=height)
    show_chart(ch)


def donut(s, height=300):
    d = to_df(s)
    ch = (alt.Chart(d).mark_arc(innerRadius=62, outerRadius=115, padAngle=0.02).encode(
        theta=alt.Theta("value:Q"),
        color=alt.Color("label:N", scale=alt.Scale(range=PALETTE), legend=alt.Legend(title=None, orient="bottom")),
        tooltip=[alt.Tooltip("label:N", title=""), alt.Tooltip("value:Q", format=",.0f")],
    ).properties(height=height))
    show_chart(ch)


def stacked(pv, height=320):
    d = pv.copy()
    d.columns = [str(c) for c in d.columns]
    row = d.index.name or "row"
    d = d.reset_index().melt(id_vars=row, var_name="series", value_name="value")
    d[row] = d[row].astype(str)
    ch = (alt.Chart(d).mark_bar(cornerRadiusEnd=3).encode(
        x=alt.X(f"{row}:N", title=None, axis=alt.Axis(labelAngle=-30)),
        y=alt.Y("value:Q", title=None, axis=alt.Axis(format="~s", gridColor=GRID)),
        color=alt.Color("series:N", scale=alt.Scale(range=PALETTE), legend=alt.Legend(title=None, orient="bottom")),
        tooltip=[alt.Tooltip(f"{row}:N"), "series:N", alt.Tooltip("value:Q", format=",.0f")],
    ).properties(height=height))
    show_chart(ch)


def heatmap(df, scheme="blues", reverse=False, fmt=",.0f"):
    d = df.copy()
    d.columns = [str(c) for c in d.columns]
    row = d.index.name or "row"
    long = d.reset_index().melt(id_vars=row, var_name="col", value_name="value")
    mid = (long["value"].max() + long["value"].min()) / 2
    order = list(d.columns)
    base = alt.Chart(long).encode(
        x=alt.X("col:N", title=None, sort=order, axis=alt.Axis(labelAngle=0, orient="top")),
        y=alt.Y(f"{row}:N", title=None, sort=list(d.index)),
    )
    rect = base.mark_rect(cornerRadius=4, stroke="white", strokeWidth=2).encode(
        color=alt.Color("value:Q", scale=alt.Scale(scheme=scheme, reverse=reverse), legend=None),
        tooltip=[alt.Tooltip(f"{row}:N"), "col:N", alt.Tooltip("value:Q", format=fmt)],
    )
    txt = base.mark_text(fontSize=12, fontWeight="bold").encode(
        text=alt.Text("value:Q", format=fmt),
        color=alt.condition((alt.datum.value > mid) != reverse, alt.value("white"), alt.value("#0F172A")),
    )
    show_chart((rect + txt).properties(height=max(120, 38 * len(d.index) + 30)))


# ---------------------------------------------------------------- data access
def connect(db_path):
    uri = Path(db_path).resolve().as_uri() + "?mode=ro"
    return sqlite3.connect(uri, uri=True)


@st.cache_data(show_spinner=False)
def load_sales(db_path):
    conn = connect(db_path)
    try:
        sales = pd.read_sql_query(
            """
            SELECT t.transaction_id, t.transaction_date, t.quantity, t.total_spent,
                   t.payment_method, t.location, t.discount_applied,
                   c.customer_id, c.segment,
                   cat.category_name AS category,
                   i.item_name       AS item
            FROM transactions t
            JOIN customers  c   ON c.customer_id   = t.customer_id
            JOIN categories cat ON cat.category_id = t.category_id
            LEFT JOIN items i   ON i.item_id       = t.item_id
            """,
            conn, parse_dates=["transaction_date"],
        )
    finally:
        conn.close()
    sales["year"] = sales["transaction_date"].dt.year
    sales["quarter"] = sales["transaction_date"].dt.quarter
    sales["month"] = sales["transaction_date"].dt.month
    sales["segment"] = sales["segment"].fillna("Unknown")
    return sales


def run_sql(db_path, sql):
    conn = connect(db_path)
    try:
        return pd.read_sql_query(sql, conn)
    finally:
        conn.close()


def parse_queries(text):
    out = []
    for block in text.split(";"):
        if "SELECT" not in block.upper():
            continue
        title = ""
        for ln in block.splitlines():
            m = re.match(r"--\s*(\d+\.\d+.*)", ln.strip())
            if m:
                title = m.group(1).strip()
                break
        sql = re.sub(r"--.*", "", block).strip()
        if sql:
            out.append((title or sql[:50], sql))
    return out


# ------------------------------------------------------------ decision model
@st.cache_data(show_spinner=False)
def build_decision(sales, k):
    dec = sales[sales["category"] != "Unknown"].copy()
    dec["ym"] = dec["transaction_date"].dt.to_period("M")
    last_day = dec["transaction_date"].max()
    if last_day.day < last_day.days_in_month:  # drop an incomplete last month
        dec = dec[dec["ym"] != last_day.to_period("M")]

    month_total = dec.groupby("ym")["total_spent"].sum()
    mu, sd = month_total.mean(), month_total.std()

    def classify(x):
        if x < mu - k * sd:
            return "Low"
        if x > mu + k * sd:
            return "High"
        return "Medium"

    state = month_total.apply(classify)
    cat_month = dec.pivot_table(index="ym", columns="category", values="total_spent",
                                aggfunc="sum", fill_value=0)
    payoff = cat_month.groupby(state).mean().T.reindex(columns=STATES)
    payoff = payoff.dropna(axis=1, how="all").round(2)
    payoff.index.name = "Alternative"

    counts = state.value_counts().reindex(payoff.columns).fillna(0)
    prob = counts / counts.sum()

    maximin = payoff.min(axis=1)
    maximax = payoff.max(axis=1)
    regret = payoff.max(axis=0) - payoff
    max_regret = regret.max(axis=1)
    emv = payoff.mul(prob, axis=1).sum(axis=1)

    summary = pd.DataFrame({
        "Worst case (Maximin)": maximin, "Best case (Maximax)": maximax,
        "Max regret": max_regret, "EMV": emv,
    }).round(2)

    winners = pd.Series({
        "Maximin": maximin.idxmax(), "Maximax": maximax.idxmax(),
        "Minimax Regret": max_regret.idxmin(), "EMV": emv.idxmax(),
    }, name="Best alternative")

    ranks = pd.DataFrame({
        "Maximin": maximin.rank(ascending=False, method="min"),
        "Maximax": maximax.rank(ascending=False, method="min"),
        "Minimax Regret": max_regret.rank(ascending=True, method="min"),
        "EMV": emv.rank(ascending=False, method="min"),
    }).astype(int)
    ranks["Average"] = ranks.mean(axis=1).round(2)
    ranks = ranks.sort_values("Average")
    ranks.index.name = "Alternative"

    votes = winners.value_counts()
    tied = [a for a, v in votes.items() if v == votes.max()]
    recommended = max(tied, key=lambda a: emv[a])

    return dict(payoff=payoff, prob=prob, counts=counts, regret=regret.round(2), summary=summary,
                winners=winners, ranks=ranks, votes=votes, recommended=recommended,
                n_months=len(month_total), maximin=maximin, maximax=maximax,
                max_regret=max_regret, emv=emv)


def fmt(x):
    return f"{x:,.0f}"


# ------------------------------------------------------------------- sidebar
st.sidebar.markdown("<div class='side-brand'>🛒 Retail Decision Support</div>"
                    "<div class='side-sub'>OLAP · SQL · Decision Analysis</div>", unsafe_allow_html=True)
db_path = st.sidebar.text_input("Database file", str(DB_DEFAULT))
k = st.sidebar.slider(
    "Demand-state threshold (std)", 0.25, 1.0, 0.5, 0.05,
    help="Month is 'Low' if revenue < mean - k*std, 'High' if > mean + k*std, otherwise 'Medium'.",
)

if not Path(db_path).exists():
    st.error(f"Database not found: {db_path}")
    st.info("Put `retail_store.db` in the same folder as `app.py`, or type its full path in the sidebar.")
    st.stop()

try:
    sales = load_sales(db_path)
except Exception as e:
    st.error(f"Could not read the database: {e}")
    st.stop()

if sales.empty:
    st.warning("The transactions table is empty.")
    st.stop()

st.sidebar.markdown(f"<div class='side-ok'>✅ {len(sales):,} transactions loaded</div>", unsafe_allow_html=True)
st.sidebar.caption("Tables: customers, categories, items, transactions")

# ---------------------------------------------------------------------- hero
d0, d1 = sales["transaction_date"].min(), sales["transaction_date"].max()
st.markdown(
    f"""<div class='hero'>
      <h1>Retail Store Decision Support</h1>
      <p>Explore the sales data, analyse it with OLAP, and get a data-driven recommendation.</p>
      <span class='pill'>📅 {d0:%b %Y} – {d1:%b %Y}</span>
      <span class='pill'>🧾 {len(sales):,} transactions</span>
      <span class='pill'>🏷️ {sales['category'].nunique()} categories</span>
      <span class='pill'>👥 {sales['customer_id'].nunique()} customers</span>
    </div>""",
    unsafe_allow_html=True,
)

tab_over, tab_sql, tab_olap, tab_dec, tab_rec = st.tabs(
    ["📊 Overview", "🗄️ SQL Results", "🧊 OLAP", "⚖️ Decision Analysis", "✅ Recommendation"]
)

# ------------------------------------------------------------------ overview
with tab_over:
    c1, c2, c3, c4 = st.columns(4)
    best_cat = sales.groupby("category")["total_spent"].sum().idxmax()
    kpi(c1, "💰", "Total revenue", fmt(sales["total_spent"].sum()), "all transactions")
    kpi(c2, "🧾", "Transactions", f"{len(sales):,}", f"{sales['customer_id'].nunique()} customers")
    kpi(c3, "🛍️", "Avg transaction", f"{sales['total_spent'].mean():,.2f}", "revenue per sale")
    kpi(c4, "🏆", "Top category", best_cat, "by revenue")

    section("Monthly revenue trend")
    monthly = (sales.assign(ym=sales["transaction_date"].dt.to_period("M").astype(str))
               .groupby("ym")["total_spent"].sum())
    line(monthly)

    a, b = st.columns(2)
    with a:
        section("Revenue by category")
        cat_rev = sales.groupby("category")["total_spent"].sum().sort_values(ascending=False)
        bar(cat_rev, horizontal=True, highlight=cat_rev.index[0], height=330)
    with b:
        section("Payment methods")
        donut(sales.groupby("payment_method")["total_spent"].sum())

    a, b = st.columns(2)
    with a:
        section("Revenue by customer segment")
        donut(sales.groupby("segment")["total_spent"].sum())
    with b:
        section("Revenue by location")
        bar(sales.groupby("location")["total_spent"].sum(), color=TEAL, height=300)

# ----------------------------------------------------------------------- SQL
with tab_sql:
    section("Queries from queries.sql")
    if QUERIES_FILE.exists():
        queries = parse_queries(QUERIES_FILE.read_text(encoding="utf-8"))
    else:
        queries = []
        st.warning("queries.sql not found next to app.py.")

    if queries:
        choice = st.selectbox("Choose a query", [t for t, _ in queries])
        sql = dict(queries)[choice]
        left, right = st.columns([2, 3])
        with left:
            st.markdown("**SQL**")
            st.code(sql, language="sql")
        with right:
            try:
                res = run_sql(db_path, sql)
                st.markdown(f"**Result** · {len(res):,} rows")
                st.dataframe(res)
                st.download_button("⬇️ Download CSV", res.to_csv(index=False).encode("utf-8"),
                                   file_name="query_result.csv", mime="text/csv")
            except Exception as e:
                st.error(f"Query failed: {e}")

    section("Try your own query")
    custom = st.text_area("SQL (read-only, one SELECT statement)",
                          "SELECT * FROM transactions LIMIT 10;", height=110)
    if st.button("▶ Run query", type="primary"):
        stmt = custom.strip().rstrip(";")
        if ";" in stmt or not re.match(r"(?is)^\s*(select|with)\b", stmt):
            st.error("Only a single SELECT statement is allowed.")
        else:
            try:
                out = run_sql(db_path, stmt)
                st.caption(f"{len(out):,} rows")
                st.dataframe(out)
            except Exception as e:
                st.error(f"Query failed: {e}")

# ---------------------------------------------------------------------- OLAP
with tab_olap:
    st.markdown("<span class='note'>Dimensions: Time (Year › Quarter › Month), Product (Category › Item), "
                "Location, Payment method, Segment · Measure: revenue</span>", unsafe_allow_html=True)
    op = st.radio("Operation", ["Roll-up", "Drill-down", "Slice", "Dice"], horizontal=True)

    if op == "Roll-up":
        level = st.radio("Time level", ["Month", "Quarter", "Year"], index=2, horizontal=True)
        if level == "Year":
            data = sales.groupby("year")["total_spent"].sum()
        elif level == "Quarter":
            data = sales.groupby(["year", "quarter"])["total_spent"].sum()
            data.index = [f"{y} Q{q}" for y, q in data.index]
        else:
            data = sales.groupby(["year", "month"])["total_spent"].sum()
            data.index = [f"{y}-{m:02d}" for y, m in data.index]
        a, b = st.columns([3, 2])
        with a:
            section(f"Revenue by {level.lower()}")
            bar(data, ordered=True, height=320)
        with b:
            section("Table")
            st.dataframe(data.rename("Revenue").round(2))
        section("Product roll-up: items → categories")
        bar(sales.groupby("category")["total_spent"].sum().sort_values(ascending=False),
            horizontal=True, color=TEAL, height=300)

    elif op == "Drill-down":
        years = sorted(sales["year"].unique())
        y = st.selectbox("Year", years, index=len(years) - 1)
        qdata = sales[sales["year"] == y].groupby("quarter")["total_spent"].sum()
        qdata.index = [f"Q{q}" for q in qdata.index]
        a, b = st.columns(2)
        with a:
            section(f"{y} → quarters")
            bar(qdata, ordered=True, height=280)
        q_label = st.selectbox("Quarter", list(qdata.index), index=int(np.argmax(qdata.values)))
        q = int(q_label[1:])
        mdata = sales[(sales["year"] == y) & (sales["quarter"] == q)].groupby("month")["total_spent"].sum()
        mdata.index = [pd.Timestamp(2000, m, 1).strftime("%b") for m in mdata.index]
        with b:
            section(f"{y} {q_label} → months")
            bar(mdata, ordered=True, color=TEAL, height=280)
        section("Category → items")
        cat = st.selectbox("Category", sorted(sales["category"].unique()))
        items = (sales[(sales["category"] == cat) & sales["item"].notna()]
                 .groupby("item")["total_spent"].sum().sort_values(ascending=False).head(10))
        bar(items, horizontal=True, color="#8B5CF6", height=340)

    elif op == "Slice":
        c1, c2, c3 = st.columns(3)
        dim = c1.selectbox("Fix this dimension", ["location", "payment_method", "segment", "category", "year"])
        val = c2.selectbox("Value", sorted(sales[dim].dropna().unique().tolist()))
        row_dim = c3.selectbox("Show by", [d for d in ["category", "location", "payment_method", "segment"] if d != dim])
        sub = sales[sales[dim] == val]
        k1, k2, k3 = st.columns(3)
        kpi(k1, "🔪", "Slice", f"{dim} = {val}", "fixed dimension")
        kpi(k2, "💰", "Revenue", fmt(sub["total_spent"].sum()), f"{sub['total_spent'].sum() / sales['total_spent'].sum():.1%} of total")
        kpi(k3, "🧾", "Transactions", f"{len(sub):,}", "in this slice")
        pv = sub.pivot_table(index=row_dim, columns="year", values="total_spent",
                             aggfunc="sum", fill_value=0).round(0)
        section(f"Revenue by {row_dim} and year")
        stacked(pv)
        st.dataframe(pv)

    else:  # Dice
        c1, c2 = st.columns(2)
        with c1:
            all_loc = sorted(sales["location"].dropna().unique())
            locs = st.multiselect("Location", all_loc, default=all_loc[:1])
            all_cat = sorted(sales["category"].unique())
            cats = st.multiselect("Category", all_cat, default=all_cat[:2])
        with c2:
            all_yr = sorted(sales["year"].unique())
            yrs = st.multiselect("Year", all_yr, default=all_yr[-2:])
            all_pay = sorted(sales["payment_method"].dropna().unique())
            pays = st.multiselect("Payment method", all_pay, default=all_pay)
        sub = sales[sales["location"].isin(locs) & sales["category"].isin(cats)
                    & sales["year"].isin(yrs) & sales["payment_method"].isin(pays)]
        if sub.empty:
            st.warning("No data for this combination of filters.")
        else:
            k1, k2, k3 = st.columns(3)
            kpi(k1, "🎲", "Sub-cube revenue", fmt(sub["total_spent"].sum()), f"{sub['total_spent'].sum() / sales['total_spent'].sum():.1%} of total")
            kpi(k2, "🧾", "Transactions", f"{len(sub):,}", "after filters")
            kpi(k3, "🛍️", "Avg transaction", f"{sub['total_spent'].mean():,.2f}", "revenue per sale")
            pv = sub.pivot_table(index="category", columns=["year", "quarter"],
                                 values="total_spent", aggfunc="sum", fill_value=0).round(0)
            pv.columns = [f"{y} Q{q}" for y, q in pv.columns]
            section("Revenue by category and quarter")
            heatmap(pv, scheme="blues")

# ------------------------------------------------------------ decision tab
D = build_decision(sales, k)

with tab_dec:
    st.markdown(
        "<div class='card'><b>Decision problem:</b> which product category should the manager focus on next month?"
        "<br><span class='note'><b>Alternatives:</b> product categories &nbsp;·&nbsp; "
        "<b>States of nature:</b> market demand (Low / Medium / High) from monthly store revenue &nbsp;·&nbsp; "
        "<b>Payoff:</b> average monthly revenue of the category in that state (costs are not in the data)</span></div>",
        unsafe_allow_html=True,
    )

    a, b = st.columns([1, 2])
    with a:
        section("States of nature")
        sdf = pd.DataFrame({"Months": D["counts"].astype(int), "Probability": D["prob"].round(3)})
        sdf.index.name = "State"
        st.dataframe(sdf)
        st.caption(f"{D['n_months']} complete months analysed")
    with b:
        section("Payoff matrix (average monthly revenue)")
        heatmap(D["payoff"], scheme="blues")

    section("Regret table (best payoff in the state − payoff of the alternative)")
    heatmap(D["regret"], scheme="oranges")

    section("Criteria results")
    st.dataframe(D["summary"])

    section("Comparison of the decisions")
    a, b = st.columns(2)
    with a:
        st.markdown("**Maximin** · worst case, higher is better")
        bar(D["maximin"].sort_values(ascending=False), horizontal=True, highlight=D["winners"]["Maximin"], height=290)
        st.markdown("**Minimax Regret** · max regret, lower is better")
        bar(D["max_regret"].sort_values(), horizontal=True, highlight=D["winners"]["Minimax Regret"], ordered=True, height=290)
    with b:
        st.markdown("**Maximax** · best case, higher is better")
        bar(D["maximax"].sort_values(ascending=False), horizontal=True, highlight=D["winners"]["Maximax"], height=290)
        st.markdown("**EMV** · expected revenue, higher is better")
        bar(D["emv"].sort_values(ascending=False), horizontal=True, highlight=D["winners"]["EMV"], height=290)

    section("Rank of each alternative (1 = best, sorted by average rank)")
    heatmap(D["ranks"].drop(columns="Average"), scheme="greens", reverse=True, fmt=".0f")

    with st.expander("How the criteria work"):
        st.markdown(
            "- **Maximin (pessimistic):** take the worst payoff of each alternative, choose the largest.\n"
            "- **Maximax (optimistic):** take the best payoff of each alternative, choose the largest.\n"
            "- **Minimax Regret:** regret = best payoff in the state − payoff of the alternative; "
            "take the largest regret of each alternative, choose the smallest.\n"
            "- **EMV:** sum of probability × payoff for each alternative, choose the largest."
        )

# ---------------------------------------------------------- recommendation
with tab_rec:
    rec, votes, W = D["recommended"], D["votes"], D["winners"]
    n_votes = int(votes.get(rec, 0))
    st.markdown(
        f"<div class='rec'><div class='tag'>RECOMMENDED CATEGORY</div>"
        f"<div class='name'>{rec}</div>"
        f"<div class='sub'>Chosen by {n_votes} of 4 criteria · expected monthly revenue {fmt(D['emv'][rec])}</div></div>",
        unsafe_allow_html=True,
    )

    vals = {
        "Maximin": (f"worst case {fmt(D['maximin'].max())}", "Safest choice"),
        "Maximax": (f"best case {fmt(D['maximax'].max())}", "Highest upside"),
        "Minimax Regret": (f"max regret {fmt(D['max_regret'].min())}", "Least regret"),
        "EMV": (f"expected {fmt(D['emv'].max())}", "Best on average"),
    }
    cols = st.columns(4)
    for col, name in zip(cols, ["Maximin", "Maximax", "Minimax Regret", "EMV"]):
        pick = W[name]
        badge = "<span class='badge-ok'>✓ matches</span>" if pick == rec else "<span class='badge-no'>different</span>"
        col.markdown(
            f"<div class='card'><div class='crit-name'>{name}</div>"
            f"<div class='crit-pick'>{pick}</div>"
            f"<div class='kpi-sub'>{vals[name][0]} · {vals[name][1]}</div>{badge}</div>",
            unsafe_allow_html=True,
        )

    a, b = st.columns(2)
    with a:
        section("Why this recommendation")
        reasons = [
            f"<b>{rec}</b> is chosen by <b>{n_votes} of 4</b> decision criteria (ties are broken by the highest EMV).",
            f"By <b>EMV</b>, <b>{W['EMV']}</b> gives the highest expected revenue ({fmt(D['emv'].max())}) "
            f"when each demand state is weighted by how often it occurred.",
            f"The safest option (<b>Maximin</b>) is <b>{W['Maximin']}</b>; the most optimistic (<b>Maximax</b>) is <b>{W['Maximax']}</b>.",
            f"<b>Minimax Regret</b> points to <b>{W['Minimax Regret']}</b>, which never loses more than "
            f"{fmt(D['max_regret'].min())} versus the best choice in any state.",
        ]
        html = "".join(f"<div class='step'><div class='dot'>{i}</div><div>{r}</div></div>"
                       for i, r in enumerate(reasons, 1))
        st.markdown(f"<div class='card'>{html}</div>", unsafe_allow_html=True)
    with b:
        section("Suggested actions")
        acts = [f"Run promotions and keep extra stock for <b>{rec}</b>."]
        if W["Maximin"] != rec:
            acts.append(f"Keep <b>{W['Maximin']}</b> as the low-risk fallback if demand looks weak.")
        if W["Maximax"] != rec:
            acts.append(f"Watch <b>{W['Maximax']}</b> if demand turns out to be high (largest upside).")
        acts.append("Re-run the analysis when new sales data is added to the database.")
        html = "".join(f"<div class='step'><div class='dot'>{i}</div><div>{r}</div></div>"
                       for i, r in enumerate(acts, 1))
        st.markdown(f"<div class='card'>{html}</div>", unsafe_allow_html=True)

    section("Votes per alternative")
    allv = votes.reindex(D["payoff"].index).fillna(0).astype(int).sort_values(ascending=False)
    bar(allv, horizontal=True, highlight=rec, ordered=True, height=290, fmt=".0f")

    st.caption("Limitations: payoffs use revenue (no cost data); demand states come from the store's own "
               "monthly revenue; results depend on the threshold in the sidebar.")
