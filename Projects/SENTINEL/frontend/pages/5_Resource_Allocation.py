import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.components import ui
from frontend.components.ui import cpost, kpi, plot, table

h = ui.setup("allocation", "🚑")
locs = ui.locations()
st.caption(f"{ui.tag('sim')} Units are simulated response units. Capacity per unit is calibrated once on the baseline forecast, so fewer units means less capacity.", unsafe_allow_html=True)
cfg = ui.scenario_form("alloc", regions=locs)
with st.expander("ILP parameters (A4)"):
    c = st.columns(4)
    alpha = c[0].number_input("α weight of P(high)", 0.0, 10.0, 1.0, 0.1)
    beta = c[1].number_input("β weight of volatility", 0.0, 10.0, 0.5, 0.1)
    kappa = c[2].slider("κ risk buffer toward high state", 0.0, 1.0, 0.5, 0.05)
    mu = c[3].number_input("μ equity weight", 0.0, 10.0, 0.5, 0.1)
cfg.update({"alpha": alpha, "beta": beta, "kappa": kappa, "mu": mu})
if st.button("Run optimization", type="primary"):
    st.session_state["alloc_result"] = ui.api_call(cpost, "/allocation/optimize", cfg)
R = st.session_state.get("alloc_result")
if R is None:
    st.info("Set the parameters and press **Run optimization**.")
    st.stop()
if not R["ok"]:
    st.error(f"Optimization not possible: {R['error']}")
    st.stop()

comp = pd.DataFrame(R["comparison"])
a4 = comp[comp["alternative"] == "A4"].iloc[0]
c = st.columns(5)
kpi(c[0], "Units deployed (A4)", f"{int(a4['units'])} / {R['inputs']['resources_effective']}", f"capacity {R['inputs']['capacity_per_unit']:.0f} incidents/unit/day", "sim")
kpi(c[1], "Expected unserved (A4)", f"{a4['expected_unserved']:.0f}", "incidents/day, probability-weighted", "sim")
kpi(c[2], "Expected coverage (A4)", f"{a4['expected_coverage']:.1%}", "", "sim")
for col, a in zip(c[3:], ("A3", "A1")):
    kpi(col, f"Unserved reduction vs {a}", f"{R['improvement_of_A4_pct'][a]:.1f}%", "A4 compared with " + comp.loc[comp.alternative == a, 'name'].iloc[0], "sim")

alloc = pd.DataFrame(R["allocations"])
alloc.insert(0, "Area", [a["name"] for a in R["areas"]])
alloc.insert(1, "Forecast demand", [round(a["demand"]) for a in R["areas"]])
alloc["P(high)"] = [f"{a['p_high']:.0%}" for a in R["areas"]]
st.subheader("Units per area")
table(alloc)
long = alloc.melt(id_vars=["Area", "Forecast demand", "P(high)"], var_name="Alternative", value_name="Units")
plot(ui.style(px.bar(long, x="Area", y="Units", color="Alternative", barmode="group", color_discrete_map=ui.ALT_COLORS), 380))

l, r = st.columns(2)
with l:
    st.subheader("Unserved demand by area (normal-demand state)")
    u = pd.DataFrame(R["unserved_by_area"])
    u.insert(0, "Area", [a["name"] for a in R["areas"]])
    plot(ui.style(px.bar(u.melt(id_vars="Area", var_name="Alternative", value_name="Unserved"), x="Area", y="Unserved", color="Alternative",
                         barmode="group", color_discrete_map=ui.ALT_COLORS), 340))
with r:
    st.subheader("Comparison by indicator")
    table(comp[["alternative", "name", "units", "expected_unserved", "expected_coverage", "expected_utilization", "unserved_S1", "unserved_S2", "unserved_S3"]].style.format(
        {"expected_unserved": "{:.0f}", "expected_coverage": "{:.1%}", "expected_utilization": "{:.1%}", "unserved_S1": "{:.0f}", "unserved_S2": "{:.0f}", "unserved_S3": "{:.0f}"}))
st.caption(f"ILP status: {R['ilp']['status']} · objective {R['ilp'].get('objective', 0):.1f}. Travel time and road networks are not modelled; "
           f"coverage here means demand within the simulated daily capacity of the assigned units.")
