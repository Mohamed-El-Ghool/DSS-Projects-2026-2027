import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.components import ui
from frontend.components.ui import plot, table
from frontend.utils import api

h = ui.setup("scenarios", "🗂️")
sc = pd.DataFrame(api.get("/scenarios"))
st.subheader("Saved scenarios")
if sc.empty:
    st.info("No saved scenarios yet. Run a decision analysis or what-if and fill in 'Save as'.")
else:
    table(sc)
    pick = st.multiselect("Compare scenarios (up to 3)", sc["ScenarioKey"].tolist(), max_selections=3,
                          format_func=lambda k: f"#{k} {sc.set_index('ScenarioKey').loc[k, 'ScenarioName']}")
    if pick:
        cols = st.columns(len(pick))
        for col, k in zip(cols, pick):
            d = api.get(f"/scenarios/{k}")
            rows = pd.DataFrame(d["decision_rows"])
            pm = rows.pivot(index="AlternativeCode", columns="StateCode", values="PayoffValue")
            with col:
                st.markdown(f"**#{k} {sc.set_index('ScenarioKey').loc[k, 'ScenarioName']}**")
                plot(ui.style(px.imshow(pm, text_auto=".1f", color_continuous_scale="Tealgrn", aspect="auto", zmin=40, zmax=100), 260), key=f"pm{k}")
                rec = rows[rows["SelectedAlternative"] == 1]["AlternativeCode"].iloc[0]
                st.caption(f"Recommended: {rec}")
                al = pd.DataFrame(d["allocation_rows"])
                a4 = al[al["AlternativeCode"] == "A4"][["AreaName", "AssignedResourceCount"]]
                table(a4.rename(columns={"AreaName": "Area", "AssignedResourceCount": "A4 units"}))
st.subheader("Audit log (every API analysis run)")
au = pd.DataFrame(api.get("/audit", limit=100))
table(au) if not au.empty else st.info("No runs logged yet.")
