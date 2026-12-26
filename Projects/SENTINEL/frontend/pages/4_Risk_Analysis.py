import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import folium
import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components

from frontend.components import ui
from frontend.components.ui import cget, plot, table

h = ui.setup("risk", "🗺️")
c1, c2 = st.columns(2)
day = c1.number_input("Planning day", 1, 14, 1)
wx = c2.selectbox("Weather scenario", ["None", "Heatwave", "Cold snap", "Heavy rain", "Snowstorm"])
R = cget("/risk/areas", day=int(day), weather_scenario=wx)
df = pd.DataFrame(R["rows"])
th = R["thresholds"]
st.caption(f"{ui.tag('pred')} classes for {R['date']}. Class definition: relative demand (count / 28-day mean) below {th['low']:.2f} = Low, above {th['high']:.2f} = High "
           f"(train-period {int(th['quantiles'][0] * 100)}th / {int(th['quantiles'][1] * 100)}th percentiles).", unsafe_allow_html=True)

m = folium.Map(location=[df["latitude"].mean(), df["longitude"].mean()], zoom_start=10, tiles="OpenStreetMap", control_scale=True)
# OpenStreetMap tiles need no API key. The CSS filter turns them into a dark map to match the theme.
m.get_root().header.add_child(folium.Element(
    "<style>.leaflet-tile-pane{filter:invert(1) hue-rotate(180deg) brightness(.92) contrast(.88) saturate(.55);}"
    ".leaflet-container{background:#0b1220 !important;}.sent-legend{background:rgba(19,28,46,.92);color:#e6edf7;padding:8px 10px;border-radius:8px;"
    "font:12px/1.6 sans-serif;border:1px solid #1f2b44;}.sent-legend i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;}</style>"))
for r in df.itertuples():
    folium.CircleMarker([r.latitude, r.longitude], radius=8 + r.forecast / 40, color=ui.RISK_COLORS[r.risk_class], fill=True, fill_opacity=.75,
                        tooltip=f"{r.name}: {r.forecast:.0f} incidents · {r.risk_class} (P high {r.p_high:.0%})").add_to(m)
m.fit_bounds([[df["latitude"].min() - .02, df["longitude"].min() - .02], [df["latitude"].max() + .02, df["longitude"].max() + .02]])
legend = ("<div class='sent-legend' style='position:absolute;top:12px;right:12px;z-index:9999'>"
          + "".join(f"<div><i style='background:{c}'></i>{n}</div>" for n, c in ui.RISK_COLORS.items()) + "</div>")
m.get_root().html.add_child(folium.Element(legend))
components.html(m.get_root().render(), height=430)  # static embed: no custom-component host calls, works on any page URL
st.caption("Circle size = forecast incidents, colour = predicted risk class. Locations of simulated areas are approximate.")

a, b = st.columns([3, 2])
with a:
    d = df.sort_values("p_high", ascending=False)
    table(d[["name", "borough", "forecast", "risk_class", "p_low", "p_normal", "p_high", "cluster"]].style.format(
        {"forecast": "{:.0f}", "p_low": "{:.0%}", "p_normal": "{:.0%}", "p_high": "{:.0%}"}))
with b:
    plot(ui.style(px.pie(df, names="risk_class", color="risk_class", color_discrete_map=ui.RISK_COLORS, hole=.5, title="Class mix"), 300))

st.subheader("Historical pattern for an area")
area = st.selectbox("Area", df["area_code"].tolist(), format_func=lambda c: df.set_index("area_code").loc[c, "name"])
S = cget("/incidents/summary", area=area)
d = pd.DataFrame(S["daily"])
d["date"] = pd.to_datetime(d["date"])
d["dow"] = d["date"].dt.day_name()
d["month"] = d["date"].dt.month
heat = d.pivot_table(index="dow", columns="month", values="incidents", aggfunc="mean").reindex(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
plot(ui.style(px.imshow(heat, aspect="auto", color_continuous_scale="Blues", labels=dict(color="Avg incidents"), title="Average daily incidents: weekday × month"), 340))

st.subheader("Why this forecast? (SHAP)")
st.caption("SHAP shows how the model arrived at the next-day number for this area. It describes the model, it is not proof of cause.")
ex = ui.api_call(cget, "/models/explain", area=area, weather_scenario=wx)
if ex:
    e = pd.DataFrame(ex["contributions"])
    e["effect"] = e["shap"].map(lambda v: "raises forecast" if v > 0 else "lowers forecast")
    fig = px.bar(e.iloc[::-1], x="shap", y="feature", orientation="h", color="effect", color_discrete_map={"raises forecast": ui.RED, "lowers forecast": ui.CYAN},
                 hover_data=["value"], title=f"Local explanation ({ex['date']}) — units: change in demand relative to the 28-day mean")
    plot(ui.style(fig, 380))
    st.caption(f"Model base value {ex['base_value']:.3f} → predicted relative demand {ex['prediction_ratio']:.3f} × 28-day mean {ex['baseline_28d']:.0f}.")
meta = cget("/models/metrics")
if meta.get("shap_global"):
    g = pd.Series(meta["shap_global"]["mean_abs"]).sort_values().tail(12).reset_index()
    g.columns = ["feature", "mean |SHAP|"]
    plot(ui.style(px.bar(g, x="mean |SHAP|", y="feature", orientation="h", title="Global feature influence (test sample)"), 380))

st.subheader("Area clusters (K-Means)")
cl = cget("/models/clusters")
cdf = pd.DataFrame(cl["rows"])
st.caption(f"k = {cl['k']}, silhouette = {cl['silhouette']:.2f} (chosen from k = 2..5). Clusters group areas by demand level and variability. They are descriptive, not a forecast.")
plot(ui.style(px.scatter(cdf, x="avg_daily", y="cv", color="cluster_name", size="peak_daily_p95", hover_name="area_code",
                         labels={"avg_daily": "Average daily incidents", "cv": "Coefficient of variation"}), 340))
