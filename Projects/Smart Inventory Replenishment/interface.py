"""Smart Inventory Replenishment - Decision Support Interface (Streamlit).

Run:  streamlit run app.py
Needs inventory.db (created by 03_sql_analysis.py) in the same folder.
"""
import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Smart Inventory DSS", page_icon="📦", layout="wide")


@st.cache_resource
def get_con():
    return duckdb.connect("inventory.db", read_only=True)


def q(sql, params=None):
    return get_con().execute(sql, params or []).fetchdf()


# ---------------- Sidebar: user inputs ----------------
st.sidebar.title("📦 Smart Inventory DSS")
page = st.sidebar.radio(
    "Go to",
    ["1. Business Overview", "2. Analysis Explorer",
     "3. Compare Alternatives", "4. Recommendation"],
)
st.sidebar.divider()
st.sidebar.subheader("Decision settings")
items = q("SELECT DISTINCT item FROM sales ORDER BY item")["item"].tolist()
stores = q("SELECT DISTINCT store FROM sales ORDER BY store")["store"].tolist()
item = st.sidebar.selectbox("Item", items, index=items.index(15))
store = st.sidebar.selectbox("Store", stores, index=stores.index(2))
price = st.sidebar.number_input("Selling price", 0.0, value=10.0, step=0.5)
cost = st.sidebar.number_input("Purchase cost", 0.0, value=6.0, step=0.5)
salvage = st.sidebar.number_input("Salvage value", 0.0, value=2.0, step=0.5)
alts = st.sidebar.multiselect("Order quantities", [50, 100, 150, 200, 250, 300, 400],
                              default=[100, 200, 300])
alts = sorted(alts) or [100, 200, 300]


# ---------------- Decision model ----------------
@st.cache_data
def demand_states(item, store):
    d = q("SELECT sales FROM sales WHERE item=? AND store=?", [item, store])["sales"]
    q1, q3 = d.quantile(0.25), d.quantile(0.75)
    groups = {"Low": d[d <= q1], "Medium": d[(d > q1) & (d <= q3)], "High": d[d > q3]}
    return d, q1, q3, pd.DataFrame({
        "State": list(groups),
        "Days": [len(g) for g in groups.values()],
        "Avg demand": [g.mean() for g in groups.values()],
        "Probability": [len(g) / len(d) for g in groups.values()],
    })


def run_model(states, alts, price, cost, salvage):
    names = states["State"].tolist()
    dem, prob = states["Avg demand"].tolist(), states["Probability"].tolist()
    pay = pd.DataFrame(
        [[min(a, x) * price + max(a - x, 0) * salvage - a * cost for x in dem] for a in alts],
        index=[f"Order {a}" for a in alts], columns=names)
    regret = pay.max(axis=0) - pay
    res = pd.DataFrame({
        "Worst payoff": pay.min(axis=1), "Best payoff": pay.max(axis=1),
        "Max regret": regret.max(axis=1),
        "EMV": (pay * prob).sum(axis=1),
    })
    picks = {"Maximin": res["Worst payoff"].idxmax(), "Maximax": res["Best payoff"].idxmax(),
             "Minimax Regret": res["Max regret"].idxmin(), "EMV": res["EMV"].idxmax()}
    return pay, regret, res, picks


demand, q1, q3, states = demand_states(item, store)
payoff, regret, summary, picks = run_model(states, alts, price, cost, salvage)
st.title("Smart Inventory Replenishment")
st.caption(f"Decision focus: Item {item} in Store {store}")

# ---------------- Page 1 ----------------
if page.startswith("1"):
    st.header("Business overview")
    st.write("**Problem:** how many units should the store order for one day when demand is "
             "uncertain? Too little means lost sales; too much means unsold stock.")
    tot = q("SELECT COUNT(*) n, SUM(sales) s, COUNT(DISTINCT store) st, COUNT(DISTINCT item) it, "
            "MIN(date) a, MAX(date) b FROM sales").iloc[0]
    c = st.columns(4)
    c[0].metric("Records", f"{int(tot.n):,}")
    c[1].metric("Total units sold", f"{int(tot.s):,}")
    c[2].metric("Stores / Items", f"{int(tot.st)} / {int(tot.it)}")
    c[3].metric("Period", f"{tot.a:%Y} – {tot.b:%Y}")
    l, r = st.columns(2)
    yearly = q("SELECT EXTRACT(YEAR FROM date)::INT AS year, SUM(sales) units FROM sales GROUP BY 1 ORDER BY 1")
    l.plotly_chart(px.line(yearly, x="year", y="units", markers=True, title="Total sales by year"),
                   width="stretch")
    top = q("SELECT item, SUM(sales) units FROM sales GROUP BY item ORDER BY units DESC LIMIT 10")
    top["item"] = "Item " + top["item"].astype(str)
    r.plotly_chart(px.bar(top, x="item", y="units", title="Top 10 items"), width="stretch")
    bs = q("SELECT 'Store '||store AS store, SUM(sales) units FROM sales GROUP BY store ORDER BY units DESC")
    st.plotly_chart(px.bar(bs, x="store", y="units", title="Sales by store"), width="stretch")

# ---------------- Page 2 ----------------
elif page.startswith("2"):
    st.header("Analysis explorer (OLAP)")
    t1, t2, t3, t4 = st.tabs(["Slice", "Dice", "Roll-up", "Drill-down"])
    with t1:
        st.caption(f"Slice: fix Item = {item}, view by store")
        df = q("SELECT store, SUM(sales) total, ROUND(AVG(sales),2) avg_daily FROM sales "
               "WHERE item=? GROUP BY store ORDER BY total DESC", [item])
        st.dataframe(df, width="stretch", hide_index=True)
        st.plotly_chart(px.bar(df, x="store", y="total"), width="stretch")
    with t2:
        sel = st.multiselect("Stores", stores, default=[s for s in (2, 8) if s in stores])
        yrs = st.slider("Years", 2013, 2017, (2016, 2017))
        if sel:
            sl = ",".join(str(int(s)) for s in sel)
            df = q(f"SELECT store, EXTRACT(YEAR FROM date)::INT AS year, SUM(sales) total FROM sales "
                   f"WHERE item=? AND store IN ({sl}) AND EXTRACT(YEAR FROM date) BETWEEN ? AND ? "
                   f"GROUP BY 1,2 ORDER BY 2,1", [item, yrs[0], yrs[1]])
            df["store"] = "Store " + df["store"].astype(str)
            st.plotly_chart(px.bar(df, x="year", y="total", color="store", barmode="group"),
                            width="stretch")
            st.dataframe(df, width="stretch", hide_index=True)
    with t3:
        st.caption("Roll-up: monthly → yearly → grand total (GROUP BY ROLLUP)")
        df = q("SELECT EXTRACT(YEAR FROM date)::INT AS year, EXTRACT(MONTH FROM date)::INT AS month, "
               "SUM(sales) total FROM sales GROUP BY ROLLUP(year, month) ORDER BY year NULLS LAST, month NULLS LAST")
        st.dataframe(df.astype(object).fillna("ALL"), width="stretch", hide_index=True)
    with t4:
        y = st.selectbox("Year", [2013, 2014, 2015, 2016, 2017], index=4)
        m = q("SELECT EXTRACT(MONTH FROM date)::INT AS month, SUM(sales) total FROM sales "
              "WHERE EXTRACT(YEAR FROM date)=? GROUP BY 1 ORDER BY 1", [y])
        st.plotly_chart(px.bar(m, x="month", y="total", title=f"Monthly sales {y}"),
                        width="stretch")
        mo = st.selectbox("Drill into month", list(range(1, 13)))
        d = q("SELECT date, SUM(sales) total FROM sales WHERE EXTRACT(YEAR FROM date)=? "
              "AND EXTRACT(MONTH FROM date)=? GROUP BY date ORDER BY date", [y, mo])
        st.plotly_chart(px.line(d, x="date", y="total", title=f"Daily sales {y}-{mo:02d}"),
                        width="stretch")

# ---------------- Page 3 ----------------
elif page.startswith("3"):
    st.header("Compare decision alternatives")
    st.subheader("Demand states")
    st.caption(f"Low ≤ {q1:.0f} (Q1) · Medium ≤ {q3:.0f} (Q3) · High > {q3:.0f}")
    st.dataframe(states.style.format({"Avg demand": "{:.2f}", "Probability": "{:.2%}"}),
                 width="stretch", hide_index=True)
    a, b = st.columns(2)
    a.subheader("Payoff matrix")
    a.dataframe(payoff.style.format("{:.2f}"), width="stretch")
    b.subheader("Regret matrix")
    b.dataframe(regret.style.format("{:.2f}"), width="stretch")
    st.subheader("Criteria summary")
    st.dataframe(summary.style.format("{:.2f}"), width="stretch")
    pl = payoff.reset_index(names="Order").melt("Order", var_name="Demand", value_name="Profit")
    st.plotly_chart(px.bar(pl, x="Order", y="Profit", color="Demand", barmode="group",
                           title="Profit by order quantity and demand state"),
                    width="stretch")
    st.subheader("Which criterion picks what")
    st.table(pd.DataFrame({"Criterion": picks.keys(), "Recommended order": picks.values()}))
    st.caption("Maximin = cautious · Maximax = optimistic · Minimax Regret = avoid big "
               "missed opportunities · EMV = best on average using historical probabilities.")

# ---------------- Page 4 ----------------
else:
    st.header("Recommended decision")
    votes = pd.Series(picks).value_counts()
    best = summary["EMV"].idxmax()
    consensus = votes.index[0]
    st.success(f"### {best}\nHighest expected profit: **{summary.loc[best, 'EMV']:.2f}** · "
               f"chosen by **{list(picks.values()).count(best)} of 4** criteria")
    c = st.columns(4)
    for col, (k, v) in zip(c, picks.items()):
        col.metric(k, v)
    st.markdown(
        f"- **Why:** {best} has the highest EMV and a maximum regret of "
        f"{summary.loc[best, 'Max regret']:.2f}.\n"
        f"- **Where criteria disagree:** optimistic Maximax looks only at the best case, "
        f"so it can favour a larger order.\n"
        f"- **Caution:** price, cost and salvage are assumptions (edit them in the sidebar); "
        f"probabilities are historical frequencies, not guarantees.")
    if consensus != best:
        st.info(f"Most criteria favour {consensus}, while EMV favours {best}.")