import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from frontend.components import ui
from frontend.components.ui import cget, plot, table

h = ui.setup("forecast", "📈")
locs = pd.DataFrame(ui.locations())
meta = cget("/models/metrics")

c1, c2, c3 = st.columns(3)
horizon = c1.slider("Forecast horizon (days)", 1, 28, 7)
area = c2.selectbox("Area", ["All areas"] + locs["area_code"].tolist(), format_func=lambda c: c if c == "All areas" else locs.set_index("area_code").loc[c, "name"])
wx = c3.selectbox("Weather scenario for forecast days", ["None", "Heatwave", "Cold snap", "Heavy rain", "Snowstorm"],
                  help="None = climatology (average weather for the calendar day). Other options override tmax/tmin/prcp.")
F = cget("/forecast", horizon=horizon, area=None if area == "All areas" else area, weather_scenario=wx)
fd = pd.DataFrame(F["rows"])
fd["date"] = pd.to_datetime(fd["date"])
st.caption(f"{ui.tag('pred')} model **{F['model']}** · version {F['model_version']} · {F['interval_note']}", unsafe_allow_html=True)

tab = st.tabs(["Forecast", "Actual vs predicted (test period)", "Model comparison", "Area table"])
with tab[0]:
    g = fd.groupby("date")[["forecast", "lower", "upper"]].sum().reset_index()
    S = cget("/incidents/summary", area=None if area == "All areas" else area)
    hist = pd.DataFrame(S["daily"]).tail(60)
    hist["date"] = pd.to_datetime(hist["date"])
    f = go.Figure()
    f.add_scatter(x=hist["date"], y=hist["incidents"], name="Historical", line=dict(color=ui.CYAN))
    f.add_scatter(x=g["date"], y=g["upper"], mode="lines", line=dict(width=0), showlegend=False, hoverinfo="skip")
    f.add_scatter(x=g["date"], y=g["lower"], mode="lines", fill="tonexty", fillcolor="rgba(245,158,11,.18)", line=dict(width=0), name="10-90% residual band")
    f.add_scatter(x=g["date"], y=g["forecast"], name="Forecast", line=dict(color=ui.AMBER, width=3))
    f.update_layout(title="Demand: last 60 days and forecast" + (" (selected area)" if area != "All areas" else " (all areas)"))
    plot(ui.style(f, 420))
    st.caption("The band is the empirical 10th–90th percentile of validation errors (summed across areas when several are shown, so it is only indicative).")
with tab[1]:
    bt = cget("/forecast/backtest", area=None if area == "All areas" else area)
    b = pd.DataFrame(bt["rows"])
    b["date"] = pd.to_datetime(b["date"])
    models = [c for c in b.columns if c not in ("date", "area_code", "count")]
    g = b.groupby("date")[["count"] + models].sum().reset_index()
    f = go.Figure()
    f.add_scatter(x=g["date"], y=g["count"], name="Actual", line=dict(color="#e6edf7", width=3))
    for m, col in zip(models, [ui.RED, ui.BLUE, ui.CYAN]):
        f.add_scatter(x=g["date"], y=g[m], name=m, line=dict(color=col, dash="dot"))
    plot(ui.style(f, 420))
    st.caption(f"Held-out test period {meta['split']['test'][0]} → {meta['split']['test'][1]}. Models were fit on earlier data only (chronological split).")
with tab[2]:
    res = pd.DataFrame(meta["forecast"]["test_metrics"]).T.reset_index().rename(columns={"index": "Model"})
    res["vs baseline (WAPE)"] = (1 - res["WAPE"] / res.loc[res["Model"].str.startswith("Seasonal"), "WAPE"].iloc[0]).map(lambda v: f"{v:+.1%}")
    table(res.style.format({"MAE": "{:.1f}", "RMSE": "{:.1f}", "WAPE": "{:.3f}"}))
    plot(ui.style(px.bar(res.melt(id_vars="Model", value_vars=["MAE", "RMSE"]), x="Model", y="value", color="variable", barmode="group"), 320))
    st.info(f"Selected on validation WAPE: **{meta['forecast']['selected']}**. Validation WAPE: " + ", ".join(f"{k} {v:.3f}" for k, v in meta["forecast"]["validation_wape"].items()))
with tab[3]:
    pv = fd.pivot_table(index="area_code", columns="date", values="forecast").round(0)
    pv.columns = [c.strftime("%m-%d") for c in pv.columns]
    pv.insert(0, "area", [locs.set_index("area_code").loc[a, "name"] for a in pv.index])
    table(pv.reset_index())
