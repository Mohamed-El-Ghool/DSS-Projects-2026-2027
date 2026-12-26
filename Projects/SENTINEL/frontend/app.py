"""SENTINEL dashboard entry point: builds the page menu (translated) and runs the selected page.
Run:  streamlit run frontend/app.py   (or: python run.py start)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from frontend.utils.i18n import tr

lang = st.session_state.get("lang", "en")
PAGES = [("overview", "pages/1_Executive_Overview.py", "🛰️", "overview"), ("explorer", "pages/2_Data_Explorer.py", "🔎", "data-explorer"),
         ("forecast", "pages/3_Demand_Forecasting.py", "📈", "demand-forecasting"), ("risk", "pages/4_Risk_Analysis.py", "🗺️", "risk-analysis"),
         ("allocation", "pages/5_Resource_Allocation.py", "🚑", "resource-allocation"), ("decision", "pages/6_Decision_Analysis.py", "⚖️", "decision-analysis"),
         ("whatif", "pages/7_What_If_Simulator.py", "🧪", "what-if"), ("models", "pages/8_Model_Performance.py", "🧠", "model-performance"),
         ("quality", "pages/9_Data_Quality.py", "✅", "data-quality"), ("scenarios", "pages/10_Scenarios_Audit.py", "🗂️", "scenarios-audit")]
nav = st.navigation([st.Page(path, title=tr(key, lang), icon=icon, url_path=url, default=(i == 0)) for i, (key, path, icon, url) in enumerate(PAGES)])
nav.run()
