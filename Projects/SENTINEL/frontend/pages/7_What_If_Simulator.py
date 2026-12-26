import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.components import ui
from frontend.components.ui import cpost, kpi, plot, table

h = ui.setup("whatif", "🧪")
locs = ui.locations()
st.caption(f"{ui.tag('sim')} Compare a baseline with a changed scenario. The page says whether the ML model predicted again or whether the change is an assumption on a fixed prediction.", unsafe_allow_html=True)
if "wi" not in st.session_state:
    st.session_state["wi"] = None

l, r = st.columns(2)
with l:
    st.markdown("#### Baseline")
    base = ui.scenario_form("wb", show_probs=False)
with r:
    st.markdown("#### Scenario")
    # demo scenario from the brief: 25% fewer units and +30% demand
    scen = ui.scenario_form("ws", defaults={"resources": 45, "growth_pct": 30}, regions=locs, show_probs=False)
save = st.text_input("Save the scenario as (optional)", "")
c = st.columns([1, 1, 4])
if c[0].button("Run what-if", type="primary"):
    payload = {"baseline": base, "scenario": scen}
    if save:
        payload["save_as"] = save
    st.session_state["wi"] = ui.api_call(cpost, "/simulation/what-if", payload)
if c[1].button("Clear"):
    st.session_state["wi"] = None
W = st.session_state["wi"]
if W is None:
    st.info("Defaults reproduce the demo: units 60 → 45 (−25%) and demand +30%.")
    st.stop()
B, S = W["baseline"], W["scenario"]
st.markdown(f"**Prediction basis:** {W['prediction_note']}")
if not S.get("ok"):
    st.error(f"Scenario is not feasible: {S.get('error')}")
    st.stop()
if not B.get("ok"):
    st.error(f"Baseline is not feasible: {B.get('error')}")
    st.stop()

cb = {x["alternative"]: x for x in B["comparison"]}
cs = {x["alternative"]: x for x in S["comparison"]}
c = st.columns(4)
kpi(c[0], "Units (effective)", f"{S['inputs']['resources_effective']}", f"baseline {B['inputs']['resources_effective']}", "sim")
dt = sum(a["demand"] for a in S["areas"]) - sum(a["demand"] for a in B["areas"])
kpi(c[1], "City demand / day", f"{sum(a['demand'] for a in S['areas']):,.0f}", f"{dt:+,.0f} vs baseline", "sim")
kpi(c[2], "Expected unserved (A4)", f"{cs['A4']['expected_unserved']:.0f}", f"{cs['A4']['expected_unserved'] - cb['A4']['expected_unserved']:+.0f} vs baseline {cb['A4']['expected_unserved']:.0f}", "sim")
kpi(c[3], "Recommendation", S["recommendation"]["alternative"], "changed from " + B["recommendation"]["alternative"] if W["recommendation_changed"] else f"unchanged ({B['recommendation']['alternative']})", "sim")

st.subheader("Allocation before and after (A4, risk-based ILP)")
df = pd.DataFrame(W["area_diff"])
long = df.melt(id_vars=["name"], value_vars=["A4_before", "A4_after"], var_name="Run", value_name="Units")
long["Run"] = long["Run"].map({"A4_before": "Baseline", "A4_after": "Scenario"})
plot(ui.style(px.bar(long, x="name", y="Units", color="Run", barmode="group", color_discrete_sequence=[ui.BLUE, ui.CYAN], labels={"name": ""}), 360))
df["Δ units"] = df["A4_after"] - df["A4_before"]
df["Δ demand"] = (df["demand_after"] - df["demand_before"]).round(0)
table(df[["name", "demand_before", "demand_after", "A4_before", "A4_after", "Δ units", "Δ demand"]].rename(columns={"name": "Area"}).style.format({"demand_before": "{:.0f}", "demand_after": "{:.0f}"}))

st.subheader("Payoff matrices")
a, b = st.columns(2)
for col, X, title in ((a, B, "Baseline"), (b, S, "Scenario")):
    with col:
        m = pd.DataFrame(X["payoff"]["matrix"], index=X["payoff"]["alternatives"], columns=X["payoff"]["states"])
        plot(ui.style(px.imshow(m, text_auto=".1f", color_continuous_scale="Tealgrn", aspect="auto", title=title, zmin=40, zmax=100), 300))

st.subheader("Decision changes")
dc = pd.DataFrame([{"Criterion": k.replace("_", " ").title(), "Baseline": v["before"], "Scenario": v["after"], "Changed": "yes" if v["changed"] else "no"} for k, v in W["decision_changes"].items()])
table(dc)
st.markdown(f'<div class="sent-rec"><b>Scenario recommendation</b><br>{S["recommendation"]["summary"]}</div>', unsafe_allow_html=True)
kp = pd.DataFrame(W["kpi_change"]).T.reset_index().rename(columns={"index": "Alternative"})
with st.expander("Expected unserved demand and coverage, all alternatives"):
    table(kp.style.format({c: "{:.1f}" for c in kp.columns if c.startswith("expected_unserved")} | {c: "{:.1%}" for c in kp.columns if c.startswith("expected_coverage")}))
if W.get("scenario_key"):
    st.success(f"Scenario saved as #{W['scenario_key']}")
