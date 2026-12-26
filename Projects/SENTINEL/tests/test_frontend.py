"""Frontend tests: API client behaviour, i18n, and every Streamlit page run against a live API (Streamlit AppTest)."""
import os
import socket
import threading
import time

import httpx
import pytest
import uvicorn

from frontend.utils import api
from src.config import ROOT
from frontend.utils.i18n import T, tr


@pytest.fixture(scope="module")
def live_api():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    from backend.main import app
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    th = threading.Thread(target=server.run, daemon=True)
    th.start()
    for _ in range(100):
        try:
            httpx.get(f"http://127.0.0.1:{port}/api/v1/health", timeout=1)
            break
        except Exception:
            time.sleep(0.1)
    old = api.API_URL
    api.API_URL = f"http://127.0.0.1:{port}"
    os.environ["API_URL"] = api.API_URL
    yield api.API_URL
    api.API_URL = old
    server.should_exit = True


def test_i18n_keys_match():
    assert set(T["en"]) == set(T["ar"]) and tr("nope") == "nope" and tr("overview", "ar") != tr("overview", "en")


def test_api_client_unreachable(monkeypatch):
    monkeypatch.setattr(api, "API_URL", "http://127.0.0.1:1")
    with pytest.raises(api.ApiError) as e:
        api.get("/health")
    assert "Cannot reach the API" in str(e.value)


def test_api_client_validation_error_is_readable(live_api):
    with pytest.raises(api.ApiError) as e:
        api.post("/decision/analyze", {"resources": -5})
    assert e.value.status == 422 and "resources" in str(e.value)
    assert api.get("/health")["status"] == "ok"


PAGES = ["frontend/pages/1_Executive_Overview.py", "frontend/pages/2_Data_Explorer.py", "frontend/pages/3_Demand_Forecasting.py", "frontend/pages/4_Risk_Analysis.py",
         "frontend/pages/5_Resource_Allocation.py", "frontend/pages/6_Decision_Analysis.py", "frontend/pages/7_What_If_Simulator.py",
         "frontend/pages/8_Model_Performance.py", "frontend/pages/9_Data_Quality.py", "frontend/pages/10_Scenarios_Audit.py"]


@pytest.mark.parametrize("page", PAGES)
def test_every_page_renders_without_exception(live_api, page):
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / page), default_timeout=120).run()
    assert not at.exception, [str(e.value) for e in at.exception]
    assert at.title and "SENTINEL" not in at.error, [e.value for e in at.error]


def test_page_shows_helpful_message_when_api_down(monkeypatch):
    from streamlit.testing.v1 import AppTest
    import streamlit as st
    st.cache_data.clear()
    monkeypatch.setattr(api, "API_URL", "http://127.0.0.1:1")
    at = AppTest.from_file(str(ROOT / "frontend/pages/1_Executive_Overview.py"), default_timeout=60).run()
    assert at.error and "API not reachable" in at.error[0].value


def test_decision_page_run_and_scenario_update(live_api):
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "frontend/pages/6_Decision_Analysis.py"), default_timeout=180).run()
    at.number_input(key="dec_res").set_value(45)
    at.slider(key="dec_gr").set_value(30)
    next(b for b in at.button if b.label == "Run decision analysis").click()
    at.run()
    assert not at.exception
    assert any("Recommended:" in m.value for m in at.markdown)
    assert at.session_state["dec_result"]["inputs"]["resources"] == 45


def test_decision_page_infeasible_input_shows_error(live_api):
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "frontend/pages/6_Decision_Analysis.py"), default_timeout=180).run()
    at.number_input(key="dec_res").set_value(5)
    next(b for b in at.button if b.label == "Run decision analysis").click()
    at.run()
    assert not at.exception and any("minimum" in e.value for e in at.error)


def test_whatif_page_flow(live_api):
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "frontend/pages/7_What_If_Simulator.py"), default_timeout=180).run()
    next(b for b in at.button if b.label == "Run what-if").click()
    at.run()
    assert not at.exception and at.session_state["wi"]["scenario"]["inputs"]["resources"] == 45
    next(b for b in at.button if b.label == "Clear").click()
    at.run()
    assert at.session_state["wi"] is None


def test_explorer_empty_selection_handled(live_api):
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "frontend/pages/2_Data_Explorer.py"), default_timeout=120).run()
    next(b for b in at.selectbox if b.label == "Borough").select("Staten Island")
    at.run()
    assert not at.exception


def test_entry_point_builds_navigation(live_api):
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "frontend/app.py"), default_timeout=120).run()
    assert not at.exception, [str(e.value) for e in at.exception]


def test_arabic_mode_translates_headings_widgets_and_kpis(live_api):
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "frontend/pages/6_Decision_Analysis.py"), default_timeout=180)
    at.session_state["lang"] = "ar"
    at.run()
    assert not at.exception, [str(e.value) for e in at.exception]
    assert at.title[0].value.endswith("تحليل القرار")
    assert any(b.label == "تشغيل تحليل القرار" for b in at.button)
    assert any(n.label == "الوحدات المتاحة (محاكاة)" for n in at.number_input)
    assert not any(b.label == "Run decision analysis" for b in at.button)
    at.session_state["lang"] = "en"
    at.run()
    assert any(b.label == "Run decision analysis" for b in at.button)


def test_translate_helper():
    from frontend.utils.i18n import AR, translate
    assert translate("Payoff matrix") == AR["Payoff matrix"]
    assert translate('<span class="sent-tag sim">Simulation</span> Unknown text').endswith("Unknown text")
    assert translate("not in dictionary") == "not in dictionary"
