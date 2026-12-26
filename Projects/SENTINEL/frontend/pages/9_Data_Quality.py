import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import pandas as pd
import streamlit as st

from frontend.components import ui
from frontend.components.ui import cget, table

h = ui.setup("quality", "✅")
q = ui.api_call(cget, "/data/quality")
if not q:
    st.stop()
rep, src = q["report"], q["source"]
c = st.columns(4)
ui.kpi(c[0], "Overall", "PASS" if rep["passed"] else "FAIL", f"{sum(x['passed'] for x in rep['checks'])}/{len(rep['checks'])} checks")
ui.kpi(c[1], "Hourly rows", f"{rep['rows']['hourly']:,}")
ui.kpi(c[2], "Areas", str(rep["rows"]["areas"]))
ui.kpi(c[3], "Period", rep["period"][0][:10] + " →", rep["period"][1][:10])
st.subheader("Source")
st.json(src, expanded=False)
st.subheader("Checks")
df = pd.DataFrame(rep["checks"])
df["status"] = df["passed"].map({True: "✅ pass", False: "❌ fail"})
table(df[["status", "name", "detail"]])
st.caption("The ETL stops if any check fails (quality gate). Results come from data/processed/data_quality.json written by src/data/quality.py.")
