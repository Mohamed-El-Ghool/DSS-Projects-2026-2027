import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from frontend.components import ui
from frontend.components.ui import cget, cpost, kpi, plot, t

h = ui.setup("overview")
summ = cget("/incidents/summary")
risk = cget("/risk/areas", day=1)
fc = cget("/forecast", horizon=7)
rows = pd.DataFrame(risk["rows"])
k = summ["kpis"]
next_total = sum(r["forecast"] for r in risk["rows"])
dec = ui.api_call(cpost, "/decision/analyze", {"resources": 60})

c = st.columns(3)
c2 = st.columns(3)
kpi(c[0], t("total_incidents"), f"{k['total_incidents']:,}", f"{k['days']} days · {k['high_severity']:,} high severity", "hist")
kpi(c[1], t("areas"), f"{k['areas']}", "from the warehouse dimension", "hist")
resp = k["avg_response_seconds"]
kpi(c[2], t("avg_response"), f"{resp / 60:.1f} min" if resp else "n/a", "mean of recorded response times", "hist")
kpi(c2[0], t("pred_demand"), f"{next_total:,.0f}", f"incidents on {risk['date']}", "pred")
n_high = int((rows["risk_class"] == "High").sum())
kpi(c2[1], t("high_areas"), f"{n_high} / {len(rows)}", "classifier output for the next day", "pred")
if dec and dec.get("ok"):
    kpi(c2[2], t("recommended"), dec["recommendation"]["alternative"], f"{dec['recommendation']['name']} · {dec['inputs']['resources_effective']} units", "sim")
else:
    kpi(c2[2], t("resources"), "60", "default simulated fleet", "sim")

st.write("")
a, b = st.columns([3, 2])
daily = pd.DataFrame(summ["daily"])
daily["date"] = pd.to_datetime(daily["date"])
with a:
    st.subheader("Citywide demand: history and 7-day forecast")
    tail = daily.tail(90)
    f = go.Figure()
    f.add_scatter(x=tail["date"], y=tail["incidents"], name="Historical", line=dict(color=ui.CYAN))
    fd = pd.DataFrame({"date": pd.to_datetime(list(fc["city_total"])), "v": list(fc["city_total"].values())})
    f.add_scatter(x=fd["date"], y=fd["v"], name="Forecast (model)", line=dict(color=ui.AMBER, dash="dash"))
    plot(ui.style(f, 360))
with b:
    st.subheader("Next-day risk by area")
    rr = rows.sort_values("forecast")
    fig = px.bar(rr, x="forecast", y="name", color="risk_class", orientation="h", color_discrete_map=ui.RISK_COLORS,
                 labels={"forecast": "Forecast incidents", "name": ""})
    plot(ui.style(fig, 360))

d, e = st.columns(2)
with d:
    st.subheader("Incidents by borough")
    bb = pd.DataFrame(summ["by_borough"])
    plot(ui.style(px.bar(bb, x="borough", y="incidents", color="borough"), 300))
with e:
    st.subheader("Hourly profile")
    hp = pd.DataFrame(summ["hourly_profile"])
    plot(ui.style(px.area(hp, x="hour", y="incidents"), 300))

if dec and dec.get("ok"):
    st.markdown(f'<div class="sent-rec"><b>{ui.translate('Decision summary') if ui.lang() == 'ar' else 'Decision summary'}</b> {ui.tag("sim")}<br>{dec["recommendation"]["summary"]}</div>', unsafe_allow_html=True)
