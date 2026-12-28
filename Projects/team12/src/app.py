"""
app.py  -  Streamlit dashboard of the New Branch Investment Decision Support System
Run from the project root:   streamlit run src/app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # so "import database" works from anywhere

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import decision_model as dm
import olap_analysis as olap
import sql_analysis as sqa
from database import DB_PATH, ensure_db, get_connection, load_decision_inputs, load_sales_flat

st.set_page_config(page_title="New Branch Investment DSS", page_icon="🏬", layout="wide")

PALETTE = ["#1F4E79", "#2E86AB", "#F18F01", "#C73E1D", "#6A994E", "#7B2D8E"]
LOC_COLORS = {"Shopping Mall": "#1F4E79", "Downtown": "#F18F01", "Residential Area": "#6A994E"}
STATE_ORDER = dm.STATE_ORDER
MEASURE_LABELS = {"revenue": "Revenue", "net_profit": "Net profit", "customers": "Customers",
                  "cost_of_goods": "Cost of goods", "operating_cost": "Operating cost", "rent": "Rent"}

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
div[data-testid="stMetric"] {background: #F4F7FB; border: 1px solid #D9E2EF; border-left: 5px solid #1F4E79;
    padding: 12px 16px; border-radius: 10px;}
div[data-testid="stMetric"] label {color: #3b4a5a;}
.hero {background: linear-gradient(90deg,#1F4E79,#2E86AB); color: white; padding: 22px 28px; border-radius: 14px; margin-bottom: 18px;}
.hero h1 {color: white; margin: 0; font-size: 2rem;} .hero p {margin: 6px 0 0 0; opacity: .92;}
.reco {background:#EAF6EC; border:1px solid #A9D5B0; border-left: 6px solid #2E8B57; padding: 16px 20px; border-radius: 10px;}
.note {background:#FFF8E6; border:1px solid #F0D58C; padding: 10px 14px; border-radius: 8px; font-size: 0.92rem;}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------ helpers
def show_df(df: pd.DataFrame, height: int | None = None) -> None:
    """Display a dataframe with readable number formats."""
    fmt = {}
    for c in df.columns:
        if pd.api.types.is_float_dtype(df[c]):
            fmt[c] = "{:,.2f}" if ("pct" in str(c).lower() or "%" in str(c)) else "{:,.0f}"
        elif pd.api.types.is_integer_dtype(df[c]) and str(c) not in {"year", "quarter", "month", "opened_year", "sale_id"}:
            fmt[c] = "{:,}"
    kwargs = {"height": height} if height else {}
    try:
        st.dataframe(df.style.format(fmt), hide_index=True, width="stretch", **kwargs)
    except TypeError:
        st.dataframe(df.style.format(fmt), hide_index=True, use_container_width=True, **kwargs)


def show_fig(fig) -> None:
    fig.update_layout(margin=dict(l=10, r=10, t=50, b=10), legend_title_text="")
    try:
        st.plotly_chart(fig, width="stretch")
    except TypeError:
        st.plotly_chart(fig, use_container_width=True)


def egp_m(x: float) -> str:
    return f"EGP {x / 1e6:,.2f} M"


def hero(title: str, subtitle: str) -> None:
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


# ------------------------------------------------------------------ data (cached)
@st.cache_resource
def _conn():
    return get_connection(ensure_db())


@st.cache_data
def load_flat() -> pd.DataFrame:
    return load_sales_flat(_conn())


@st.cache_data
def load_inputs():
    return load_decision_inputs(_conn())


@st.cache_data
def load_branch_table() -> pd.DataFrame:
    return pd.read_sql_query("""SELECT b.*, r.region_name FROM branches b JOIN regions r ON r.region_id=b.region_id""", _conn())


flat = load_flat()
alts, states, scen = load_inputs()

# ------------------------------------------------------------------ shared decision settings
def default_cfg() -> dict:
    p = dict(zip(states["state_name"], states["probability"]))
    return {"p_low": float(p["Low Demand"]), "p_med": float(p["Medium Demand"]), "rev": 0, "cost": 0, "inv": 0,
            "mode": "Calculated from assumptions", "manual": None}


def cfg() -> dict:
    if "cfg" not in st.session_state:                 # normal dict => survives page changes
        st.session_state["cfg"] = default_cfg()
    return st.session_state["cfg"]


def current_probs() -> dict:
    c = cfg()
    high = round(1 - c["p_low"] - c["p_med"], 4)
    return {"Low Demand": c["p_low"], "Medium Demand": c["p_med"], "High Demand": max(high, 0.0)}


def current_payoff() -> pd.DataFrame:
    c = cfg()
    base = dm.build_payoff_matrix(scen, alts, c["rev"] / 100, c["cost"] / 100, c["inv"] / 100)
    if c["mode"] == "Edit payoff matrix manually" and c["manual"] is not None:
        return c["manual"].reindex(index=base.index, columns=base.columns) * 1e6
    return base


# ------------------------------------------------------------------ PAGE 1
def page_overview() -> None:
    hero("🏬 New Branch Investment Decision Support System",
         "Where should the company open its next branch? Compare locations under uncertain market demand.")
    st.markdown(
        "A retail company wants to **expand by opening one new branch**. It can choose a *shopping mall*, "
        "*downtown*, a *residential area*, or **do nothing**. Nobody knows whether market demand will be low, "
        "medium or high, so the system combines **historical data (SQL + OLAP)** with **decision theory** "
        "(Maximin, Maximax, Minimax Regret and Expected Monetary Value) to recommend the best investment.")
    st.markdown('<div class="note">⚠️ <b>Data note:</b> all data in this project is <b>synthetic</b> (generated by '
                '<code>src/data_preparation.py</code> with documented assumptions). It is not real company data.</div>',
                unsafe_allow_html=True)
    st.write("")
    revenue = flat["revenue"].sum()
    costs = (flat["cost_of_goods"] + flat["operating_cost"] + flat["rent"]).sum()
    profit = flat["net_profit"].sum()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total branches", flat["branch"].nunique())
    c2.metric("Total revenue", egp_m(revenue))
    c3.metric("Total costs", egp_m(costs))
    c4.metric("Total profit", egp_m(profit), f"{100 * profit / revenue:.1f}% margin")
    st.caption(f"Historical period: {flat['year'].min()}–{flat['year'].max()} · "
               f"{len(flat):,} sales records · {flat['region'].nunique()} regions · "
               f"{flat['product_category'].nunique()} product categories")
    left, right = st.columns(2)
    yearly = flat.groupby("year", as_index=False)[["revenue", "net_profit"]].sum()
    fig = px.bar(yearly.melt("year", var_name="Measure", value_name="EGP"), x="year", y="EGP", color="Measure",
                 barmode="group", title="Revenue and net profit per year", color_discrete_sequence=PALETTE)
    fig.update_xaxes(type="category")
    with left:
        show_fig(fig)
    bt = flat.groupby("location_type", as_index=False)["net_profit"].sum()
    with right:
        show_fig(px.pie(bt, names="location_type", values="net_profit", hole=0.45, title="Share of net profit by location type",
                        color="location_type", color_discrete_map=LOC_COLORS))
    st.subheader("How to use this dashboard")
    st.markdown("""
1. **Business Analysis** – understand past sales, profit and branch performance.
2. **SQL Analysis** – 11 SQL queries (SELECT, JOIN, COUNT, SUM, AVG, MIN, MAX, GROUP BY, HAVING) with explanations.
3. **OLAP Analysis** – interactive Roll-up, Drill-down, Slice and Dice.
4. **Investment Alternatives** – the 4 options with investment, rent, customers and revenue estimates.
5. **Decision Modeling** – payoff and regret matrices; change probabilities and assumptions and watch the decision update.
6. **Final Recommendation** – what each criterion recommends and the final decision.""")


# ------------------------------------------------------------------ PAGE 2
def page_business() -> None:
    hero("📊 Business Analysis", "Historical performance of the 9 existing branches (synthetic data).")
    f1, f2 = st.columns(2)
    years = f1.multiselect("Year", sorted(flat["year"].unique()), default=sorted(flat["year"].unique()))
    regions = f2.multiselect("Region", sorted(flat["region"].unique()), default=sorted(flat["region"].unique()))
    d = flat[flat["year"].isin(years) & flat["region"].isin(regions)]
    if d.empty:
        st.warning("No data for this selection."); return
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Revenue", egp_m(d["revenue"].sum()))
    c2.metric("Net profit", egp_m(d["net_profit"].sum()))
    c3.metric("Net margin", f"{100 * d['net_profit'].sum() / d['revenue'].sum():.1f}%")
    c4.metric("Customers", f"{d['customers'].sum():,.0f}")

    t1, t2, t3 = st.tabs(["Sales & revenue", "Profit", "Branch comparison"])
    with t1:
        m = d.groupby(["year_month", "location_type"], as_index=False)["revenue"].sum()
        show_fig(px.line(m, x="year_month", y="revenue", color="location_type", title="Monthly revenue by location type",
                         color_discrete_map=LOC_COLORS))
        a, b = st.columns(2)
        cat = d.groupby("product_category", as_index=False)["revenue"].sum()
        with a:
            show_fig(px.bar(cat.sort_values("revenue"), x="revenue", y="product_category", orientation="h",
                            title="Revenue by product category", color_discrete_sequence=PALETTE))
        reg = d.groupby(["region", "location_type"], as_index=False)["revenue"].sum()
        with b:
            show_fig(px.bar(reg, x="region", y="revenue", color="location_type", title="Revenue by region and location type",
                            color_discrete_map=LOC_COLORS))
    with t2:
        y = d.groupby("year", as_index=False)[["revenue", "cost_of_goods", "operating_cost", "rent", "net_profit"]].sum()
        costs = y.melt("year", value_vars=["cost_of_goods", "operating_cost", "rent"], var_name="Cost type", value_name="EGP")
        fig = px.bar(costs, x="year", y="EGP", color="Cost type", title="Costs per year (stacked)", color_discrete_sequence=PALETTE)
        fig.add_trace(go.Scatter(x=y["year"], y=y["revenue"], name="Revenue", mode="lines+markers", line=dict(color="black")))
        fig.update_xaxes(type="category")
        show_fig(fig)
        pm = d.groupby(["product_category", "location_type"], as_index=False)[["revenue", "net_profit"]].sum()
        pm["net_margin_pct"] = 100 * pm["net_profit"] / pm["revenue"]
        show_fig(px.density_heatmap(pm, x="location_type", y="product_category", z="net_margin_pct", text_auto=".1f",
                                    title="Net margin (%) by location type and category", color_continuous_scale="Blues"))
    with t3:
        br = d.groupby(["branch", "location_type"], as_index=False)[["revenue", "net_profit", "customers"]].sum()
        br["net_margin_pct"] = 100 * br["net_profit"] / br["revenue"]
        a, b = st.columns(2)
        with a:
            show_fig(px.bar(br.sort_values("net_profit"), x="net_profit", y="branch", orientation="h", color="location_type",
                            title="Net profit by branch", color_discrete_map=LOC_COLORS))
        with b:
            show_fig(px.scatter(br, x="revenue", y="net_margin_pct", size="customers", color="location_type", text="branch",
                                title="Revenue vs net margin (bubble = customers)", color_discrete_map=LOC_COLORS))
        show_df(br.sort_values("net_profit", ascending=False))
    st.info("**Business reading:** malls bring the largest revenue but not always the best margin, because their rent and "
            "operating cost are the highest. Residential branches are smaller but steadier. This is exactly the "
            "risk/return trade-off that the decision model quantifies.")


# ------------------------------------------------------------------ PAGE 3
def page_sql() -> None:
    hero("🗄️ SQL Analysis", "11 queries on the SQLite database – read from database/analysis_queries.sql.")
    queries = sqa.load_queries()
    labels = [f"{q.qid} – {q.title}" for q in queries]
    show_all = st.toggle("Show all queries one after the other", value=False)
    chosen = queries if show_all else [queries[labels.index(st.selectbox("Choose a query", labels))]]
    for q in chosen:
        st.subheader(f"{q.qid} – {q.title}")
        st.markdown(f"**Business question:** {q.question}")
        st.caption(f"SQL concepts used: {q.concepts}")
        st.code(q.sql, language="sql")
        show_df(sqa.run_query(_conn(), q))
        st.markdown(f"**What the result means:** {q.explanation}")
        st.divider()
    with st.expander("✍️ Try your own SELECT query (read-only)"):
        sql = st.text_area("SQL", "SELECT region_name, COUNT(*) AS branches\nFROM branches b JOIN regions r ON r.region_id = b.region_id\nGROUP BY region_name;")
        if st.button("Run query"):
            if not sql.strip().lower().startswith("select"):
                st.error("Only SELECT statements are allowed.")
            else:
                try:
                    import sqlite3
                    ro = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
                    show_df(pd.read_sql_query(sql, ro)); ro.close()
                except Exception as e:                         # show SQL errors to the student
                    st.error(f"SQL error: {e}")


# ------------------------------------------------------------------ PAGE 4
def page_olap() -> None:
    hero("🧊 OLAP Analysis", "Data warehouse star schema: fact_sales + dimensions (time, region/branch, product, demand).")
    st.caption("Measures: revenue, costs, net profit, customers.  Time hierarchy: Month → Quarter → Year.  "
               "Location hierarchy: Branch → Region.")
    measure = st.selectbox("Measure to chart", list(MEASURE_LABELS), format_func=MEASURE_LABELS.get, index=1)
    t1, t2, t3, t4 = st.tabs(["⬆️ Roll-up", "⬇️ Drill-down", "🔪 Slice", "🎲 Dice"])

    with t1:
        st.markdown("**Roll-up** = summarise to a *higher* level of a hierarchy (less detail).")
        hier = st.radio("Hierarchy", ["Time (Month → Quarter → Year)", "Location (Branch → Region)"], horizontal=True)
        level = st.selectbox("Roll up to level", ["Month", "Quarter", "Year"] if hier.startswith("Time") else ["Branch", "Region"],
                             index=2 if hier.startswith("Time") else 1)
        r = olap.roll_up(flat, level)
        show_df(r)
        key = r.columns[0] if level != "Quarter" else None
        if level == "Quarter":
            r = r.assign(period=r["year"].astype(str) + " Q" + r["quarter"].astype(str)); key = "period"
        if level == "Branch":
            key = "branch"
        show_fig(px.bar(r, x=key, y=measure, title=f"{MEASURE_LABELS[measure]} rolled up to {level}", color_discrete_sequence=PALETTE))
        st.code(olap.EQUIVALENT_SQL["roll-up"], language="sql")
        st.info("**Decision use:** management first looks at yearly / regional totals to see the big picture and the trend.")

    with t2:
        st.markdown("**Drill-down** = go from a summary to *more detail* (Year → Quarter → Month, or Region → Branch).")
        a, b, c = st.columns(3)
        year = a.selectbox("Year", ["All years"] + sorted(flat["year"].unique().tolist()), key="dd_year")
        quarter = b.selectbox("Quarter", ["All quarters", 1, 2, 3, 4], key="dd_q", disabled=(year == "All years"))
        region = c.selectbox("Region", ["All regions"] + sorted(flat["region"].unique()), key="dd_region")
        reg = None if region == "All regions" else region
        if year == "All years":
            res = olap.drill_down(flat, "Year", region=reg); key = "year"; lvl = "Year"
        elif quarter == "All quarters":
            res = olap.drill_down(flat, "Quarter", year=year, region=reg); key = "quarter"; lvl = f"Quarters of {year}"
        else:
            res = olap.drill_down(flat, "Month", year=year, quarter=quarter, region=reg); key = "year_month"; lvl = f"Months of {year} Q{quarter}"
        st.write(f"Current level: **{lvl}**" + (f" · Region: **{reg}**" if reg else ""))
        show_df(res)
        fig = px.bar(res, x=key, y=measure, title=f"{MEASURE_LABELS[measure]} – {lvl}", color_discrete_sequence=PALETTE)
        fig.update_xaxes(type="category")
        show_fig(fig)
        if reg is None:
            st.markdown("**Drill-down by location (Region → Branch):**")
            sub = flat if year == "All years" else flat[flat["year"] == year]
            show_fig(px.bar(olap.drill_down(sub, "Branch"), x="branch", y=measure, color="region", title=f"{MEASURE_LABELS[measure]} by branch",
                            color_discrete_sequence=PALETTE))
        st.code(olap.EQUIVALENT_SQL["drill-down"], language="sql")
        st.info("**Decision use:** if a year looks weak, drilling down to quarters and months reveals *when* and *where* the problem happened.")

    with t3:
        st.markdown("**Slice** = fix **one** dimension to **one** value and look at the resulting sub-cube.")
        a, b, c = st.columns(3)
        dim = a.selectbox("Dimension to slice", list(olap.DIMENSIONS), format_func=olap.DIMENSIONS.get, index=0)
        value = b.selectbox("Value", sorted(flat[dim].unique().tolist()))
        others = [d for d in olap.DIMENSIONS if d != dim]
        by = c.selectbox("Show result by", others, format_func=olap.DIMENSIONS.get, index=others.index("location_type") if "location_type" in others else 0)
        sub = olap.slice_cube(flat, dim, value)
        st.write(f"Slice **{olap.DIMENSIONS[dim]} = {value}** → {len(sub):,} of {len(flat):,} records")
        res = olap.summarize_cube(sub, [by])
        show_df(res)
        show_fig(px.bar(res, x=by, y=measure, title=f"{MEASURE_LABELS[measure]} where {olap.DIMENSIONS[dim]} = {value}", color_discrete_sequence=PALETTE))
        st.code(olap.EQUIVALENT_SQL["slice"], language="sql")
        st.info("**Decision use:** focus on a single market, e.g. only High-demand months, to see how branches behave in that state of nature.")

    with t4:
        st.markdown("**Dice** = select a sub-cube using **several dimensions at once**.")
        a, b, c = st.columns(3)
        yrs = a.multiselect("Year", sorted(flat["year"].unique().tolist()), default=[2024, 2025], key="dc_y")
        regs = b.multiselect("Region", sorted(flat["region"].unique()), default=["Cairo"], key="dc_r")
        cats = c.multiselect("Product category", sorted(flat["product_category"].unique()), default=["Clothing"], key="dc_c")
        d1, d2 = st.columns(2)
        locs = d1.multiselect("Location type (optional)", sorted(flat["location_type"].unique()), key="dc_l")
        dems = d2.multiselect("Demand level (optional)", STATE_ORDER, key="dc_d")
        sub = olap.dice_cube(flat, {"year": yrs, "region": regs, "product_category": cats, "location_type": locs, "demand_level": dems})
        st.write(f"Dice result: **{len(sub):,}** records")
        if sub.empty:
            st.warning("The selected combination has no data.")
        else:
            by = st.selectbox("Show result by", ["year", "branch", "location_type", "product_category", "demand_level"], key="dc_by")
            res = olap.summarize_cube(sub, [by])
            show_df(res)
            fig = px.bar(res, x=by, y=measure, title=f"{MEASURE_LABELS[measure]} for the diced sub-cube", color_discrete_sequence=PALETTE)
            fig.update_xaxes(type="category")
            show_fig(fig)
            st.markdown("**Pivot view (cube cross-tab):**")
            piv = olap.pivot_cube(sub, "branch", "year", measure).reset_index()
            piv.columns = [str(c) for c in piv.columns]
            show_df(piv)
        st.code(olap.EQUIVALENT_SQL["dice"], language="sql")
        st.info("**Decision use:** answer very specific questions such as 'How did clothing perform in Cairo in 2024–2025?'")


# ------------------------------------------------------------------ PAGE 5
def page_alternatives() -> None:
    hero("📍 Investment Alternatives", "The four options and their ESTIMATED future results (not historical facts).")
    st.markdown('<div class="note"><b>Historical vs estimated:</b> sales pages use the <i>historical</i> data of existing branches. '
                'This page shows <i>estimates</i> for a NEW branch, computed from those historical averages for each demand level, '
                'multiplied by a <b>0.90 ramp-up factor</b> (a new branch is assumed to attract 90 % of the customers of a mature one). '
                'Operating cost = fixed part + variable part estimated by linear regression on the history.</div>', unsafe_allow_html=True)
    st.write("")
    cols = st.columns(4)
    for col, (_, a) in zip(cols, alts.iterrows()):
        s = scen[(scen["alt_id"] == a["alt_id"]) & (scen["state_name"] == "Medium Demand")].iloc[0]
        with col:
            st.markdown(f"#### {a['alt_name'].replace('Location ', 'Location ')}")
            st.metric("Initial investment", egp_m(a["initial_investment"]))
            st.metric("Monthly rent", f"EGP {a['monthly_rent']:,.0f}")
            st.metric("Est. customers / year (medium)", f"{s['est_annual_customers']:,.0f}")
            st.metric("Est. revenue / year (medium)", egp_m(s["est_annual_revenue"]))
            st.caption(a["description"])
    s = scen.copy()
    s["est_annual_net_profit"] = s["est_annual_revenue"] - s["est_annual_cogs"] - s["est_annual_operating_cost"] - s["est_annual_rent"]
    s["state_name"] = pd.Categorical(s["state_name"], STATE_ORDER, ordered=True)
    s = s.sort_values(["alt_id", "state_name"])
    st.subheader("Estimated annual results of each alternative")
    show_df(s[["alt_name", "state_name", "est_annual_customers", "est_annual_revenue", "est_annual_cogs",
               "est_annual_operating_cost", "est_annual_rent", "est_annual_net_profit"]])
    a, b = st.columns(2)
    with a:
        show_fig(px.bar(s[s["alt_code"] != "D"], x="alt_name", y="est_annual_revenue", color="state_name", barmode="group",
                        title="Estimated annual revenue", category_orders={"state_name": STATE_ORDER},
                        color_discrete_sequence=["#C73E1D", "#F18F01", "#6A994E"]))
    with b:
        show_fig(px.bar(s[s["alt_code"] != "D"], x="alt_name", y="est_annual_net_profit", color="state_name", barmode="group",
                        title="Estimated annual net profit (before investment)", category_orders={"state_name": STATE_ORDER},
                        color_discrete_sequence=["#C73E1D", "#F18F01", "#6A994E"]))


# ------------------------------------------------------------------ PAGE 6
def page_decision() -> None:
    hero("🎯 Decision Modeling", "Payoff matrix, regret matrix and the four decision criteria – recalculated live.")
    c = cfg()
    st.subheader("1. Assumptions you can change")
    left, right = st.columns(2)
    with left:
        st.markdown("**Probabilities of the states of nature** (must sum to 1)")
        p_low = st.slider("P(Low Demand)", 0.0, 1.0, float(c["p_low"]), 0.05)
        p_med = st.slider("P(Medium Demand)", 0.0, round(1.0 - p_low, 2), min(float(c["p_med"]), round(1.0 - p_low, 2)), 0.05)
        p_high = round(1 - p_low - p_med, 4)
        c["p_low"], c["p_med"] = p_low, p_med
        st.metric("P(High Demand) = 1 − P(Low) − P(Medium)", f"{p_high:.2f}", f"Sum = {p_low + p_med + p_high:.2f}")
        if st.button("↩️ Reset to historical frequencies"):
            d = default_cfg(); c.update({k: d[k] for k in ["p_low", "p_med", "rev", "cost", "inv", "mode", "manual"]})
            st.rerun()
        st.caption("Default 25 % / 50 % / 25 % = how often each demand level occurred in the 144 region-months of 2022–2025.")
    with right:
        st.markdown("**Payoff assumptions (what-if)**")
        c["mode"] = st.radio("Payoff source", ["Calculated from assumptions", "Edit payoff matrix manually"], horizontal=True,
                             index=["Calculated from assumptions", "Edit payoff matrix manually"].index(c["mode"]))
        if c["mode"] == "Calculated from assumptions":
            c["rev"] = st.slider("Revenue change (%)", -30, 30, int(c["rev"]), 1, help="Applies to every location (not 'Do nothing').")
            c["cost"] = st.slider("Operating costs change (%) – COGS, operating cost, rent", -30, 30, int(c["cost"]), 1)
            c["inv"] = st.slider("Initial investment change (%)", -30, 30, int(c["inv"]), 1)
        else:
            st.caption("Edit the cells below (values in EGP million). They replace the calculated payoffs.")

    base = dm.build_payoff_matrix(scen, alts, c["rev"] / 100, c["cost"] / 100, c["inv"] / 100) if c["mode"] != "Edit payoff matrix manually" \
        else dm.build_payoff_matrix(scen, alts)
    if c["mode"] == "Edit payoff matrix manually":
        edited = st.data_editor((base / 1e6).round(3), key="payoff_editor")
        c["manual"] = edited
    st.divider()

    try:
        probs = {"Low Demand": p_low, "Medium Demand": p_med, "High Demand": p_high}
        dm.validate_probabilities(probs)
        payoff = current_payoff()
        res = dm.analyze(payoff, probs)
    except ValueError as e:
        st.error(str(e)); return
    pm = payoff / 1e6

    st.subheader("2. Payoff matrix (net profit over the planning horizon, EGP million)")
    st.latex(r"\text{Payoff}(i,j) = H \times (\text{Revenue}_{ij} - \text{COGS}_{ij} - \text{OperatingCost}_{ij} - \text{Rent}_{ij}) - \text{Investment}_i")
    st.caption("H = 5 years. Negative payoff = loss. 'Do Nothing' has zero investment and zero profit.")
    show_df(pm.reset_index().rename(columns={"alt_name": "Alternative"}).round(2))
    fig = px.imshow(pm.round(2), text_auto=".2f", color_continuous_scale="RdYlGn", color_continuous_midpoint=0, aspect="auto",
                    title="Payoff heat-map (EGP million)")
    show_fig(fig)
    with st.expander("How is each payoff calculated? (all components, EGP)"):
        show_df(dm.payoff_breakdown(scen, alts))
        st.caption("Shown for the original assumptions (no what-if changes).")

    st.subheader("3. Decision criteria")
    t1, t2, t3, t4 = st.tabs(["Maximin", "Maximax", "Minimax Regret", "EMV"])
    with t1:
        st.markdown("**Maximin (pessimist):** find the *worst* payoff of every alternative, then choose the alternative whose worst case is *best*.")
        st.latex(r"\max_i \left[ \min_j \text{Payoff}(i,j) \right]")
        t = (res["Maximin"]["table"] / 1e6).round(2).reset_index(); show_df(t)
        st.success(f"Maximin recommends: **{' / '.join(res['Maximin']['best'])}** (worst case = EGP {res['Maximin']['value'] / 1e6:,.2f} M)")
    with t2:
        st.markdown("**Maximax (optimist):** find the *best* payoff of every alternative, then choose the highest.")
        st.latex(r"\max_i \left[ \max_j \text{Payoff}(i,j) \right]")
        t = (res["Maximax"]["table"] / 1e6).round(2).reset_index(); show_df(t)
        st.success(f"Maximax recommends: **{' / '.join(res['Maximax']['best'])}** (best case = EGP {res['Maximax']['value'] / 1e6:,.2f} M)")
    with t3:
        st.markdown("**Minimax Regret:** regret = how much we lose compared with the best choice *for that state of nature*. "
                    "Choose the alternative with the smallest *maximum* regret.")
        st.latex(r"\text{Regret}(i,j) = \max_k \text{Payoff}(k,j) - \text{Payoff}(i,j) \qquad \min_i \left[ \max_j \text{Regret}(i,j) \right]")
        reg = res["Minimax Regret"]["regret"] / 1e6
        out = reg.copy(); out["Maximum regret"] = reg.max(axis=1)
        st.markdown("**Regret matrix (EGP million)**")
        show_df(out.reset_index().rename(columns={"alt_name": "Alternative"}).round(2))
        st.success(f"Minimax Regret recommends: **{' / '.join(res['Minimax Regret']['best'])}** (max regret = EGP {res['Minimax Regret']['value'] / 1e6:,.2f} M)")
    with t4:
        st.markdown("**Expected Monetary Value:** weight every payoff by the probability of its state and add them up.")
        st.latex(r"\text{EMV}(i) = \sum_j P(j) \times \text{Payoff}(i,j)")
        e = res["EMV"]
        contrib = (e["contributions"] / 1e6).round(2); contrib["EMV"] = (e["table"] / 1e6).round(2)
        st.caption("Each cell = payoff × probability; the last column is the sum (EMV).")
        show_df(contrib.reset_index().rename(columns={"alt_name": "Alternative"}))
        st.success(f"EMV recommends: **{' / '.join(e['best'])}** (EMV = EGP {e['value'] / 1e6:,.2f} M)")
        show_fig(px.bar((e["table"] / 1e6).reset_index(), x="alt_name", y="EMV", title="Expected Monetary Value (EGP million)",
                        color_discrete_sequence=PALETTE))
    st.subheader("4. Summary")
    summ = res["summary"].copy(); summ["Criterion value (EGP)"] = summ["Criterion value (EGP)"]
    show_df(summ)


# ------------------------------------------------------------------ PAGE 7
def page_final() -> None:
    hero("✅ Final Recommendation", "What each criterion says, why they differ, and the final decision.")
    probs = current_probs()
    try:
        payoff = current_payoff()
        res = dm.analyze(payoff, probs)
    except ValueError as e:
        st.error(f"{e} – fix the probabilities in *Decision Modeling*."); return
    st.caption("Uses the probabilities and assumptions currently set in **Decision Modeling** "
               f"(P = {probs['Low Demand']:.2f} / {probs['Medium Demand']:.2f} / {probs['High Demand']:.2f}).")
    cols = st.columns(4)
    for col, crit in zip(cols, ["Maximin", "Maximax", "Minimax Regret", "EMV"]):
        col.metric(crit, " / ".join(res[crit]["best"]).replace("Location ", ""))
    show_df(res["summary"])
    fin = dm.final_recommendation(res)
    pm = payoff / 1e6
    ch = fin["choice"]
    votes = ", ".join(f"{k.replace('Location ', '')}: {v}" for k, v in sorted(fin["votes"].items()))
    st.markdown(f"""<div class="reco"><h3 style="margin-top:0">Recommended decision: {ch}</h3>
<p>It is supported by <b>{fin['votes'][ch]} of 4</b> criteria (votes → {votes}) and has an expected monetary value of
<b>EGP {fin['emv'] / 1e6:,.2f} M</b> over the planning horizon. Its payoff ranges from
<b>EGP {pm.loc[ch].min():,.2f} M</b> (worst case) to <b>EGP {pm.loc[ch].max():,.2f} M</b> (best case).</p></div>""", unsafe_allow_html=True)
    st.write("")
    st.subheader("Why do the criteria give different answers?")
    st.markdown("""
- **Maximin** assumes the *worst* will happen, so it prefers safe options – even if their upside is small.
- **Maximax** assumes the *best* will happen, so it prefers the option with the biggest possible profit – even if it can lose a lot.
- **Minimax Regret** does not look at the size of the profit but at *how much we would regret* the choice afterwards.
- **EMV** uses the probabilities, so it is the only criterion that reflects *how likely* each market condition is.

Because each criterion represents a different attitude to risk (pessimist, optimist, regret-averse, probability-based), the recommendations can differ.
When the data and probabilities are trusted, **EMV** is usually the most reasonable guide; the other criteria show how the decision behaves under risk attitudes.""")
    st.subheader("Sensitivity: how does EMV change with P(High Demand)?")
    ratio = probs["Low Demand"] / max(probs["Low Demand"] + probs["Medium Demand"], 1e-9)
    rows = []
    for ph in [i / 20 for i in range(21)]:
        rest = 1 - ph
        p = {"Low Demand": rest * ratio, "Medium Demand": rest * (1 - ratio), "High Demand": ph}
        e = dm.emv(payoff, p)["table"] / 1e6
        for alt, v in e.items():
            rows.append({"P(High Demand)": ph, "Alternative": alt, "EMV (EGP M)": v})
    show_fig(px.line(pd.DataFrame(rows), x="P(High Demand)", y="EMV (EGP M)", color="Alternative", title="EMV of each alternative vs probability of High demand",
                     color_discrete_sequence=PALETTE))
    st.caption("The remaining probability is split between Low and Medium in the same proportion as the current setting. "
               "Where two lines cross, the best alternative changes.")
    st.warning("The result depends on synthetic data and on the assumed probabilities. In a real project, the estimates would be "
               "validated with real company data and expert judgement before investing.")


PAGES = {"🏠 Dashboard Overview": page_overview, "📊 Business Analysis": page_business, "🗄️ SQL Analysis": page_sql,
         "🧊 OLAP Analysis": page_olap, "📍 Investment Alternatives": page_alternatives,
         "🎯 Decision Modeling": page_decision, "✅ Final Recommendation": page_final}

with st.sidebar:
    st.title("🏬 Branch DSS")
    page = st.radio("Navigation", list(PAGES), key="page")
    st.divider()
    st.caption("Decision Support Systems – university project\n\nData: synthetic · DB: SQLite · UI: Streamlit")

PAGES[page]()
