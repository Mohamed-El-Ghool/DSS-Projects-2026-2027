import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.components import ui
from frontend.components.ui import cget, plot, table

h = ui.setup("explorer", "🔎")
locs = pd.DataFrame(ui.locations())
TYPES = [r["incident_type"] for r in cget("/incidents/summary")["by_incident_type"]]
p0, p1 = date.fromisoformat(h["data_period"][0]), date.fromisoformat(h["data_period"][1])

with st.sidebar:
    st.subheader("Filters")
    rng = st.date_input("Date range", (p0, p1), min_value=p0, max_value=p1)
    boro = st.selectbox("Borough", ["All"] + sorted(locs["borough"].unique()))
    sub = locs if boro == "All" else locs[locs["borough"] == boro]
    area = st.selectbox("Area", ["All"] + sub["area_code"].tolist(), format_func=lambda c: "All" if c == "All" else sub.set_index("area_code").loc[c, "name"])
    itype = st.selectbox("Incident type", ["All"] + TYPES)
if not isinstance(rng, tuple) or len(rng) != 2:
    st.info("Pick an end date.")
    st.stop()
S = cget("/incidents/summary", start=rng[0].isoformat(), end=rng[1].isoformat(), borough=None if boro == "All" else boro,
         area=None if area == "All" else area, incident_type=None if itype == "All" else itype)
k = S["kpis"]
if k["total_incidents"] == 0:
    st.warning("No incidents match these filters.")
    st.stop()
c = st.columns(4)
ui.kpi(c[0], "Incidents", f"{k['total_incidents']:,}", f"{k['days']} days", "hist")
ui.kpi(c[1], "High severity", f"{k['high_severity']:,}", f"{100 * k['high_severity'] / k['total_incidents']:.1f}% of incidents", "hist")
ui.kpi(c[2], "Areas", str(k["areas"]), "", "hist")
ui.kpi(c[3], "Avg response", f"{(k['avg_response_seconds'] or 0) / 60:.1f} min", "", "hist")

tabs = st.tabs(["Trends", "Hour of day", "Geography", "Incident types", "OLAP cube", "SQL queries"])
with tabs[0]:
    d = pd.DataFrame(S["daily"])
    d["date"] = pd.to_datetime(d["date"])
    d["7-day mean"] = d["incidents"].rolling(7, min_periods=1).mean()
    f = px.line(d, x="date", y=["incidents", "7-day mean"])
    plot(ui.style(f))
    m = d.set_index("date")["incidents"].resample("MS").sum().reset_index()
    plot(ui.style(px.bar(m, x="date", y="incidents", title="Monthly total (roll-up)"), 300))
with tabs[1]:
    plot(ui.style(px.bar(pd.DataFrame(S["hourly_profile"]), x="hour", y="incidents")))
with tabs[2]:
    a, b = st.columns(2)
    with a:
        plot(ui.style(px.bar(pd.DataFrame(S["by_borough"]), x="borough", y="incidents", color="borough"), 340))
    with b:
        table(pd.DataFrame(S["by_area"]))
with tabs[3]:
    ty = pd.DataFrame(S["by_incident_type"])
    if ty.empty:
        st.info("No incident-type data for this filter.")
    else:
        plot(ui.style(px.treemap(ty, path=["category", "incident_type"], values="incidents"), 380))

with tabs[4]:
    st.caption("Every result below is a SQL query on the star schema (database/olap_queries.sql). The SQL text is shown.")
    op = st.radio("Operation", ["Slice", "Dice", "Roll-up", "Drill-down"], horizontal=True)
    years = sorted({int(x[:4]) for x in (h["data_period"][0], h["data_period"][1])})
    yr = st.selectbox("Year", list(range(years[0], years[-1] + 1)), index=len(range(years[0], years[-1] + 1)) - 1)
    res = None
    if op == "Slice":
        res = cget("/olap/olap_slice_year", year=yr)
        df = pd.DataFrame(res["rows"])
        plot(ui.style(px.bar(df, x="Month", y="Incidents", color="Borough", barmode="stack", title=f"Slice: Year = {yr}")))
    elif op == "Dice":
        b = st.selectbox("Borough (dice)", sorted(locs["borough"].unique()))
        ty = st.selectbox("Incident type (dice)", TYPES)
        res = cget("/olap/olap_dice", start=rng[0].isoformat(), end=rng[1].isoformat(), borough=b, incident_type=ty)
        df = pd.DataFrame(res["rows"])
        if df.empty:
            st.info("The dice selection is empty (for real data use a call type that exists).")
        else:
            plot(ui.style(px.line(df, x="FullDate", y="Incidents", color="AreaName", title=f"Dice: {rng[0]}..{rng[1]}, {b}, {ty}")))
    elif op == "Roll-up":
        lvl = st.radio("Level", ["Hour → Day", "Day → Month", "Subtotals (Year × Borough)"], horizontal=True)
        name = {"Hour → Day": "olap_rollup_daily", "Day → Month": "olap_rollup_monthly", "Subtotals (Year × Borough)": "olap_rollup_subtotals"}[lvl]
        res = cget(f"/olap/{name}", start=rng[0].isoformat(), end=rng[1].isoformat())
        df = pd.DataFrame(res["rows"])
        if name == "olap_rollup_daily":
            plot(ui.style(px.line(df, x="FullDate", y="Incidents")))
        elif name == "olap_rollup_monthly":
            df["period"] = df["Year"].astype(str) + "-" + df["Month"].astype(str).str.zfill(2)
            plot(ui.style(px.bar(df, x="period", y="Incidents")))
        else:
            table(df)
    else:
        lvl = st.radio("Level", ["City", "Borough", "Area", "Hour"], horizontal=True)
        if lvl == "City":
            res = cget("/olap/olap_drill_city")
        elif lvl == "Borough":
            res = cget("/olap/olap_drill_borough", year=yr)
        else:
            bb = st.selectbox("Borough", sorted(locs["borough"].unique()), key="dd_b")
            if lvl == "Area":
                res = cget("/olap/olap_drill_area", year=yr, borough=bb)
            else:
                nm = st.selectbox("Area", locs[locs["borough"] == bb]["name"].tolist(), key="dd_a")
                res = cget("/olap/olap_drill_hour", year=yr, area=nm)
        df = pd.DataFrame(res["rows"])
        x = df.columns[0]
        plot(ui.style(px.bar(df, x=x, y="Incidents", title=f"Drill-down level: {lvl}")))
    if res:
        with st.expander("SQL executed"):
            st.code(res["sql"], language="sql")
        table(pd.DataFrame(res["rows"]))

with tabs[5]:
    names = ["sql_select_join", "sql_group_aggregates", "sql_having_top_areas", "sql_weather_effect", "sql_incident_type_mix"]
    q = st.selectbox("Query", names)
    kw = {"min_avg_daily": st.number_input("min_avg_daily", 0, 5000, 300)} if q == "sql_having_top_areas" else {}
    r = cget(f"/olap/{q}", **kw)
    st.code(r["sql"], language="sql")
    table(pd.DataFrame(r["rows"]))
