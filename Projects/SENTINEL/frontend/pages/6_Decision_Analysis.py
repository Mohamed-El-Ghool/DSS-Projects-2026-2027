import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.components import ui
from frontend.components.ui import cpost, plot, table
from frontend.utils import api

h = ui.setup("decision", "⚖️")
st.caption(f"{ui.tag('sim')} Decision under uncertainty: 4 alternatives × 3 states of nature. Higher payoff = better (utility 0–100).", unsafe_allow_html=True)
locs = ui.locations()
cfg = ui.scenario_form("dec", regions=locs)
save = st.text_input("Save this run as scenario (optional)", "")
if save:
    cfg["save_as"] = save
if st.button("Run decision analysis", type="primary"):
    st.session_state["dec_result"] = ui.api_call(cpost, "/decision/analyze", cfg)
    st.session_state["dec_config"] = cfg
R = st.session_state.get("dec_result")
if R is None:
    st.info("Press **Run decision analysis**.")
    st.stop()
if not R.get("ok"):
    st.error(R.get("error", "The analysis could not be completed."))
    st.stop()

alts, states = R["payoff"]["alternatives"], R["payoff"]["states"]
names = {"A1": "Static", "A2": "Equal", "A3": "Demand-based", "A4": "Risk-based ILP"}
for n in R["inputs"]["notes"]:
    st.caption("ℹ️ " + n)

st.subheader("Alternatives and states of nature")
a, b = st.columns(2)
with a:
    table(pd.DataFrame([{"Code": k, "Alternative": v, "Rule": r} for (k, v), r in zip(
        [("A1", "Static Allocation"), ("A2", "Equal Allocation"), ("A3", "Demand-Based Allocation"), ("A4", "Risk-Based Optimized Allocation")],
        ["Frozen shares from the first 60 days of history", "Same units in every area", "Units proportional to forecast demand", "ILP: expected demand, risk buffer, volatility, equity"])]))
with b:
    table(pd.DataFrame([{"State": s, "Name": v["name"], "Probability": f"{v['probability']:.1%}", "Demand multiplier": f"{v['multiplier']:.3f}",
                         "Historical days": v["historical_days"]} for s, v in R["states"].items()]))
st.caption("States are derived from history: a day is Low/High when citywide demand is below/above its local trend by the documented threshold (see docs/assumptions.md). Probabilities are the share of historical days.")

M = pd.DataFrame(R["payoff"]["matrix"], index=alts, columns=states)
G = pd.DataFrame(R["regret"]["matrix"], index=alts, columns=states)
c1, c2 = st.columns(2)
with c1:
    st.subheader("Payoff matrix")
    plot(ui.style(px.imshow(M, text_auto=".1f", color_continuous_scale="Tealgrn", aspect="auto"), 300))
with c2:
    st.subheader("Regret matrix")
    plot(ui.style(px.imshow(G, text_auto=".1f", color_continuous_scale="Reds", aspect="auto"), 300))
with st.expander("Calculation details"):
    st.markdown("Utility `U = 100 × (0.5·coverage + 0.3·worst-area coverage + 0.2·utilization)`; "
                "regret = best payoff in the state − payoff of the alternative; EMV = Σ pⱼ × payoff.")
    table(pd.DataFrame(R["comparison"])[["alternative", "name", "units", "coverage_S1", "coverage_S2", "coverage_S3", "unserved_S1", "unserved_S2", "unserved_S3"]].style.format(
        {c: "{:.1%}" for c in ["coverage_S1", "coverage_S2", "coverage_S3"]} | {c: "{:.0f}" for c in ["unserved_S1", "unserved_S2", "unserved_S3"]}))

st.subheader("Decision criteria")
cr = R["criteria"]
cols = st.columns(4)
lab = {"maximin": ("Maximin", "worst-case payoff"), "maximax": ("Maximax", "best-case payoff"), "minimax_regret": ("Minimax Regret", "max regret"), "emv": ("EMV", "expected payoff")}
for col, (k, (title, unit)) in zip(cols, lab.items()):
    tie = f" (tie: {', '.join(cr[k]['tied_alternatives'])})" if len(cr[k]["tied_alternatives"]) > 1 else ""
    ui.kpi(col, title, cr[k]["alternative"], f"{unit}: {cr[k]['value']:.2f}{tie}", "sim")
crit_tbl = pd.DataFrame({lab[k][0]: cr[k]["scores"] for k in cr}, index=alts)
table(crit_tbl.reset_index().rename(columns={"index": "Alternative"}).style.format("{:.2f}", subset=list(crit_tbl.columns)))
ex = R["extra_criteria"]
st.caption(f"Extra criteria (not required): Laplace → {ex['laplace']['alternative']}, Hurwicz(α=0.5) → {ex['hurwicz']['alternative']}. Ties are broken by higher EMV.")

st.markdown(f'<div class="sent-rec"><b>Recommended: {R["recommendation"]["alternative"]} — {R["recommendation"]["name"]}</b><br>{R["recommendation"]["summary"]}</div>', unsafe_allow_html=True)
st.write("")
st.markdown("**Why the criteria can differ**")
for line in R["explanation"]:
    st.markdown("- " + line)
with st.expander("Why not the other alternatives?"):
    table(pd.DataFrame(R["why_not_others"]))

st.subheader("Sensitivity to the probability of High demand")
sw = pd.DataFrame(R["sensitivity"]["sweep"])
emv = pd.DataFrame(list(sw["emv"]))
emv.insert(0, "P(High demand)", sw["p_high"])
f = px.line(emv.melt(id_vars="P(High demand)", var_name="Alternative", value_name="EMV"), x="P(High demand)", y="EMV", color="Alternative", color_discrete_map=ui.ALT_COLORS)
base_p = R["states"]["S3"]["probability"]
f.add_vline(x=base_p, line_dash="dot", annotation_text="historical P(High)")
plot(ui.style(f, 340))
if R["sensitivity"]["switch_points"]:
    for s in R["sensitivity"]["switch_points"]:
        st.warning(f"EMV winner changes {s['from']} → {s['to']} between P(High) = {s['between_p_high'][0]:.2f} and {s['between_p_high'][1]:.2f}.")
else:
    st.success("The EMV winner does not change for any P(High) from 0 to 1 (other probabilities scaled proportionally).")
grid = pd.DataFrame(R["sensitivity"]["grid"])
grid["code"] = grid["winner"].map({a: i for i, a in enumerate(alts)})
fig = px.scatter(grid, x="p_low", y="p_high", color="winner", color_discrete_map=ui.ALT_COLORS, title="EMV winner over all probability mixes (P(Normal) = 1 − P(Low) − P(High))",
                 labels={"p_low": "P(Low demand)", "p_high": "P(High demand)"})
fig.update_traces(marker=dict(size=14, symbol="square"))
plot(ui.style(fig, 360))

d1, d2 = st.columns(2)
try:
    pdf = api.post("/decision/report", st.session_state["dec_config"])
    d1.download_button("Download PDF report", pdf, "sentinel_decision_report.pdf", "application/pdf")
except api.ApiError as e:
    d1.error(str(e))
if R.get("scenario_key"):
    d2.success(f"Saved as scenario #{R['scenario_key']}")
