"""Shared design system: theme CSS, KPI cards, banners, Plotly styling, API helpers with caching."""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from frontend.utils import api
from frontend.utils.i18n import install as install_i18n
from frontend.utils.i18n import tr, translate

NAVY, CHARCOAL, CYAN, BLUE, RED, AMBER, GREEN = "#0b1220", "#131c2e", "#22d3ee", "#3b82f6", "#ef4444", "#f59e0b", "#10b981"
RISK_COLORS = {"Low": GREEN, "Normal": BLUE, "High": RED}
ALT_COLORS = {"A1": "#64748b", "A2": "#a78bfa", "A3": BLUE, "A4": CYAN}
COLORWAY = [CYAN, BLUE, RED, AMBER, GREEN, "#a78bfa", "#f472b6", "#94a3b8"]

CSS = """
<style>
:root { --navy:#0b1220; --card:#131c2e; --line:#1f2b44; --muted:#8fa3c0; }
.block-container { padding-top: 1.6rem; max-width: 1280px; }
h1, h2, h3 { letter-spacing: .2px; }
.sent-kpi { background: var(--card); border:1px solid var(--line); border-radius:12px; padding:14px 16px; height:100%; overflow-wrap:anywhere; }
.sent-kpi .l { color: var(--muted); font-size:.78rem; text-transform:uppercase; letter-spacing:.06em; }
.sent-kpi .v { font-size:1.7rem; font-weight:650; margin-top:2px; line-height:1.15; }
.sent-kpi .s { color: var(--muted); font-size:.78rem; margin-top:2px; unicode-bidi: plaintext; }
.sent-tag { display:inline-block; padding:1px 8px; border-radius:999px; font-size:.7rem; border:1px solid var(--line); color:var(--muted); margin-inline-start:6px; text-transform:none; letter-spacing:0; }
.sent-tag.hist { color:#7dd3fc; border-color:#1d4e6b; } .sent-tag.pred { color:#fbbf24; border-color:#6b4e1d; } .sent-tag.sim { color:#f87171; border-color:#6b1d1d; }
.sent-rec { background: linear-gradient(135deg,#0f2a3d,#131c2e); border:1px solid #1d6f86; border-radius:12px; padding:16px 18px; }
div[data-testid="stMetric"] { background: var(--card); border:1px solid var(--line); border-radius:12px; padding:10px 14px; }

/* ---- responsive: columns wrap instead of squeezing, wide content scrolls ---- */
div[data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: .8rem !important; }
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"], div[data-testid="stHorizontalBlock"] > div[data-testid="column"] { min-width: min(100%, 230px) !important; }
div[data-testid="stDataFrame"], div[data-testid="stTable"] { max-width: 100%; overflow-x: auto; }
.js-plotly-plot, .plotly, iframe { max-width: 100% !important; }
div[data-testid="stTabs"] [role="tablist"] { overflow-x: auto; }
@media (max-width: 900px) {
  .block-container { padding: 3.4rem .9rem 3rem; }
  h1 { font-size: 1.55rem !important; } h2, h3 { font-size: 1.2rem !important; }
  .sent-kpi .v { font-size: 1.35rem; }
}
@media (max-width: 480px) {
  .block-container { padding: 3.4rem .6rem 3rem; }
  .sent-kpi { padding: 10px 12px; } .sent-kpi .v { font-size: 1.2rem; }
}
</style>
"""
RTL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap');
.block-container, section[data-testid="stSidebar"] { font-family: 'Cairo', 'Segoe UI', Tahoma, sans-serif; }
.block-container h1, .block-container h2, .block-container h3, .block-container h4,
.block-container [data-testid="stMarkdownContainer"], .block-container [data-testid="stCaptionContainer"],
.block-container [data-testid="stAlert"], .block-container [data-testid="stWidgetLabel"], .block-container label,
.block-container [data-testid="stExpander"] summary, .sent-kpi, .sent-rec,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"], section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] { direction: rtl; text-align: right; }
div[data-testid="stHorizontalBlock"] { direction: rtl; }
div[data-testid="stTabs"] [role="tablist"] { direction: rtl; }
/* things that must stay left-to-right */
.sent-kpi .v { direction: ltr; text-align: right; }
.js-plotly-plot, .plotly, iframe, div[data-testid="stDataFrame"], pre, code, div[data-testid="stSlider"] [data-baseweb="slider"],
div[data-testid="stNumberInput"] input, div[data-testid="stSelectbox"] div[data-baseweb="select"] { direction: ltr; }
div[data-testid="stSlider"] [data-testid="stWidgetLabel"] { direction: rtl; text-align: right; width: 100%; }
</style>
"""


def lang() -> str:
    return st.session_state.get("lang", "en")


def t(key: str) -> str:
    return tr(key, lang())


def _set_lang() -> None:
    """Radio callback: runs before the script reruns, so the page menu (built in app.py) already sees the new language.
    Stored under a plain key because widget keys are dropped when the user changes page."""
    st.session_state["lang"] = "ar" if st.session_state.get("lang_widget") == "العربية" else "en"


def setup(title_key: str, icon: str = "🛰️") -> dict:
    """Page config, theme, sidebar and API health. Stops the page with a clear message if the API/DB is not ready."""
    install_i18n()
    st.set_page_config(page_title=f"SENTINEL · {tr(title_key, lang())}", page_icon=icon, layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown("### 🛰️ SENTINEL")
        st.caption("Emergency response decision support · academic simulation")
        st.radio("Language / اللغة", ["English", "العربية"], horizontal=True, index=0 if lang() == "en" else 1,
                 key="lang_widget", on_change=_set_lang)
    if lang() == "ar":
        st.markdown(RTL_CSS, unsafe_allow_html=True)
    try:
        h = cget("/health")
    except api.ApiError as e:
        st.error(f"API not reachable. {e}")
        st.code("python run.py start   # builds data if needed, then starts the API and this dashboard", language="bash")
        st.stop()
    if not h["database_ready"] or not h["model_version"]:
        st.warning("The warehouse or the models are not ready yet.")
        st.code("python run.py all", language="bash")
        st.stop()
    with st.sidebar:
        st.caption(f"Data: **{h['data_kind']}** · {h['data_period'][0]} → {h['data_period'][1]}")
        st.caption(f"Model: {h['model_version']}")
    st.title(f"{icon} {tr(title_key, lang())}")
    return h


def tag(kind: str) -> str:
    names = {"hist": "Historical", "pred": "Model prediction", "sim": "Simulation"}
    name = translate(names[kind]) if lang() == "ar" else names[kind]
    return f'<span class="sent-tag {kind}">{name}</span>'


def kpi(col, label: str, value: str, sub: str = "", kind: str | None = None) -> None:
    if lang() == "ar":
        label, sub = translate(label), translate(sub)
    col.markdown(f'<div class="sent-kpi"><div class="l">{label}{tag(kind) if kind else ""}</div><div class="v">{value}</div>'
                 f'<div class="s">{sub}</div></div>', unsafe_allow_html=True)


def style(fig: go.Figure, height: int = 380) -> go.Figure:
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=height,
                      colorway=COLORWAY, margin=dict(l=10, r=10, t=40, b=10), legend=dict(orientation="h", y=-0.2),
                      font=dict(family="Inter, Segoe UI, sans-serif"))
    fig.update_xaxes(gridcolor="#1f2b44")
    fig.update_yaxes(gridcolor="#1f2b44")
    return fig


@st.cache_data(ttl=60, show_spinner=False)
def cget(path: str, **params):
    return api.get(path, **params)


def cpost(path: str, payload: dict):
    return api.post(path, payload)


def api_call(fn, *a, **k):
    """Runs an API call, shows API validation errors inline and returns None on failure."""
    try:
        return fn(*a, **k)
    except api.ApiError as e:
        st.error(str(e))
        return None


def scenario_form(prefix: str, defaults: dict | None = None, regions: list[dict] | None = None, show_probs: bool = True) -> dict:
    """Common scenario inputs. Returns an API-ready dict."""
    d = {"resources": 60, "availability_pct": 100, "growth_pct": 0, "weather": "None", "mode": "assumption", "day": 1, "min_units": 1}
    d.update(defaults or {})
    c1, c2, c3 = st.columns(3)
    res = c1.number_input("Available units (simulated)", 0, 1000, int(d["resources"]), 1, key=f"{prefix}_res")
    av = c1.slider("Unit availability %", 10, 100, int(d["availability_pct"]), 5, key=f"{prefix}_av")
    gr = c2.slider("Demand growth %", -50, 100, int(d["growth_pct"]), 5, key=f"{prefix}_gr")
    wx = c2.selectbox("Weather scenario", ["None", "Heatwave", "Cold snap", "Heavy rain", "Snowstorm"],
                      ["None", "Heatwave", "Cold snap", "Heavy rain", "Snowstorm"].index(d["weather"]), key=f"{prefix}_wx")
    mode = c3.radio("Weather handling", ["assumption", "reforecast"], index=["assumption", "reforecast"].index(d["mode"]), key=f"{prefix}_mode",
                    help="assumption: fixed ML prediction x documented multiplier. reforecast: the ML model predicts again with the scenario weather.")
    day = c3.number_input("Planning day (forecast step)", 1, 14, int(d["day"]), key=f"{prefix}_day")
    out = {"resources": int(res), "availability_pct": float(av), "growth_pct": float(gr), "weather": wx, "mode": mode, "day": int(day),
           "min_units": int(d.get("min_units", 1))}
    if regions:
        with st.expander("Regional demand distribution (optional multipliers)"):
            sel = st.multiselect("Areas to adjust", [r["area_code"] for r in regions], key=f"{prefix}_regsel",
                                 format_func=lambda c: next(r["name"] for r in regions if r["area_code"] == c))
            reg = {c: st.slider(next(r["name"] for r in regions if r["area_code"] == c), 0.5, 2.0, 1.0, 0.05, key=f"{prefix}_reg_{c}") for c in sel}
            if reg:
                out["regional"] = reg
    if show_probs:
        with st.expander("State probabilities (default: historical frequencies)"):
            hist_p = cget("/decision/payoff-matrix")["states"]
            if st.checkbox("Override probabilities", key=f"{prefix}_po"):
                p1 = st.slider("P(S1 Low)", 0.0, 1.0, round(hist_p["S1"]["probability"], 2), 0.01, key=f"{prefix}_p1")
                p3 = st.slider("P(S3 High)", 0.0, 1.0 - p1, min(round(hist_p["S3"]["probability"], 2), 1.0 - p1), 0.01, key=f"{prefix}_p3")
                out["probs"] = {"S1": p1, "S2": round(1 - p1 - p3, 6), "S3": p3}
                st.caption(f"P(S2 Normal) = {out['probs']['S2']:.2f}")
    return out


def plot(fig: go.Figure, key: str | None = None) -> None:
    try:
        st.plotly_chart(fig, width="stretch", key=key)
    except Exception:
        st.plotly_chart(fig, use_container_width=True, key=key)


def table(df, **kw) -> None:
    try:
        st.dataframe(df, width="stretch", hide_index=True, **kw)
    except Exception:
        st.dataframe(df, use_container_width=True, hide_index=True, **kw)


def locations() -> list[dict]:
    return cget("/locations")
