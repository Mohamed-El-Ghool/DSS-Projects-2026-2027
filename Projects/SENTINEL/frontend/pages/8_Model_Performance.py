import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.components import ui
from frontend.components.ui import cget, plot, table

h = ui.setup("models", "🧠")
m = cget("/models/metrics")
sp = m["split"]
c = st.columns(4)
ui.kpi(c[0], "Model version", m["version"].replace("v", ""), f"trained on {m['data_kind']} data", "pred")
ui.kpi(c[1], "Training period", f"{sp['train'][0]} → {sp['train'][1]}", f"{sp['rows']['train']:,} area-days")
ui.kpi(c[2], "Validation", f"{sp['validation'][0]} → {sp['validation'][1]}", f"{sp['rows']['validation']:,} area-days")
ui.kpi(c[3], "Test", f"{sp['test'][0]} → {sp['test'][1]}", f"{sp['rows']['test']:,} area-days")
st.caption("Chronological split, no shuffling. Test metrics come from models fitted on the training period only. "
           f"The deployed models are refit on all history ({m['forecast']['deployed_refit_on'][0]} → {m['forecast']['deployed_refit_on'][1]}) with the same hyperparameters.")

t1, t2, t3, t4, t5 = st.tabs(["Forecasting", "Risk classification", "Clustering", "Explainability", "Limitations"])
with t1:
    res = pd.DataFrame(m["forecast"]["test_metrics"]).T.reset_index().rename(columns={"index": "Model"})
    table(res.style.format({"MAE": "{:.1f}", "RMSE": "{:.1f}", "WAPE": "{:.3f}"}))
    plot(ui.style(px.bar(res, x="Model", y="WAPE", color="Model", title="WAPE on the test period (lower is better)"), 320))
    st.markdown(f"Target: {m['forecast']['target']}. Selected model (validation WAPE): **{m['forecast']['selected']}**.")
    st.json(m["hyperparameters"], expanded=False)
with t2:
    risk = m["risk"]
    st.markdown(f"Labels: {risk['thresholds_relative_demand']['definition']} (Low < {risk['thresholds_relative_demand']['low']:.3f}, High > {risk['thresholds_relative_demand']['high']:.3f}). "
                f"Selected: **{risk['selected']}**.")
    pick = st.radio("Model", list(risk["test"]), horizontal=True, index=list(risk["test"]).index(risk["selected"]))
    r = risk["test"][pick]
    rep = pd.DataFrame(r["report"]).T.loc[["Low", "Normal", "High", "macro avg", "weighted avg"]]
    table(rep.reset_index().rename(columns={"index": "class"}).style.format({"precision": "{:.2f}", "recall": "{:.2f}", "f1-score": "{:.2f}", "support": "{:.0f}"}))
    st.info(f"Recall for High-demand: **{r['high_recall']:.2f}** (the priority metric: missing a high-demand area is the costly error).")
    cm = pd.DataFrame(r["confusion_matrix"], index=["Actual Low", "Actual Normal", "Actual High"], columns=["Pred Low", "Pred Normal", "Pred High"])
    plot(ui.style(px.imshow(cm, text_auto=True, color_continuous_scale="Blues", aspect="auto", title="Confusion matrix (test)"), 340))
with t3:
    cl = m["clustering"]
    st.markdown(f"K-Means on area-level features {cl['features']} (train period, standardised). Chosen k = **{cl['k']}** by silhouette = **{cl['silhouette']:.2f}**.")
    plot(ui.style(px.bar(x=[str(k) for k in cl["silhouette_by_k"]], y=list(cl["silhouette_by_k"].values()), labels={"x": "k", "y": "silhouette"}), 280))
    table(pd.DataFrame(cget("/models/clusters")["rows"]).round(2))
with t4:
    fi = pd.Series(m["feature_importance_xgb_gain"]).sort_values().tail(15).reset_index()
    fi.columns = ["feature", "importance"]
    plot(ui.style(px.bar(fi, x="importance", y="feature", orientation="h", title="XGBoost feature importance (gain)"), 420))
    if m.get("shap_global"):
        g = pd.Series(m["shap_global"]["mean_abs"]).sort_values().tail(15).reset_index()
        g.columns = ["feature", "mean |SHAP|"]
        plot(ui.style(px.bar(g, x="mean |SHAP|", y="feature", orientation="h", title="Global SHAP (test sample)"), 420))
    st.warning("Importance and SHAP show what the model used, not what causes emergencies.")
with t5:
    for lim in m["limitations"]:
        st.markdown("- " + lim)
    st.markdown("- Area-level daily forecasts only; no incident-level or intra-day prediction.\n- Resource model is a simulation with a documented capacity assumption; no travel times.")
