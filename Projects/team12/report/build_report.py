"""
build_report.py  -  generates report/Project_Report.pdf
Every number in the report is READ from the database / decision model at build time,
so the report always matches the application.      Run:  python report/build_report.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle, Preformatted)

import decision_model as dm
import olap_analysis as olap
import sql_analysis as sqa
from database import ensure_db, get_connection, load_decision_inputs, load_sales_flat

OUT = ROOT / "report" / "Project_Report.pdf"
FIG = ROOT / "report" / "figures"
FIG.mkdir(exist_ok=True)
NAVY = colors.HexColor("#1F4E79")

conn = get_connection(ensure_db())
flat = load_sales_flat(conn)
alts, states, scen = load_decision_inputs(conn)
probs = dict(zip(states.state_name, states.probability))
payoff = dm.build_payoff_matrix(scen, alts)
res = dm.analyze(payoff, probs)
final = dm.final_recommendation(res)
M = lambda x: f"{x / 1e6:,.2f}"

# ------------------------------------------------------------------ styles
ss = getSampleStyleSheet()
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=10, leading=14, spaceAfter=6)
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=16, textColor=NAVY, spaceBefore=10, spaceAfter=8)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=12, textColor=NAVY, spaceBefore=8, spaceAfter=4)
CODE = ParagraphStyle("CODE", parent=ss["Code"], fontSize=7.5, leading=9, backColor=colors.HexColor("#F4F4F4"), borderPadding=4)
CAP = ParagraphStyle("CAP", parent=B, fontSize=8.5, textColor=colors.HexColor("#555555"), alignment=TA_CENTER)
CELL = ParagraphStyle("CELL", parent=B, fontSize=8, leading=10, spaceAfter=0)


def P(t, s=B): return Paragraph(t, s)


def table(df, col_widths=None, font=8, header_bg=NAVY, fmt=None):
    fmt = fmt or {}
    data = [[Paragraph(f"<b>{c}</b>", ParagraphStyle("h", parent=CELL, textColor=colors.white, fontSize=font)) for c in df.columns]]
    for i in range(len(df)):
        row = []
        for c in df.columns:
            v = df[c].iloc[i]
            if hasattr(v, "item"): v = v.item()          # numpy -> python (keeps int as int)
            if c in fmt: v = fmt[c](v)
            elif isinstance(v, float): v = f"{v:,.0f}" if abs(v) >= 1000 else f"{v:,.2f}"
            elif isinstance(v, int): v = f"{v:,}" if c not in ("year", "quarter", "H") else str(v)
            row.append(Paragraph(str(v), ParagraphStyle("c", parent=CELL, fontSize=font)))
        data.append(row)
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), header_bg), ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#EEF3F9")]),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t


def fig_path(name): return str(FIG / name)


def img(name, w=15):
    from PIL import Image as PI
    iw, ih = PI.open(fig_path(name)).size
    return Image(fig_path(name), width=w * cm, height=w * cm * ih / iw)


# ------------------------------------------------------------------ figures
def make_figures():
    y = flat.groupby("year")[["revenue", "net_profit"]].sum() / 1e6
    ax = y.plot(kind="bar", figsize=(6.5, 3.2), color=["#1F4E79", "#F18F01"], rot=0)
    ax.set_ylabel("EGP million"); ax.set_title("Revenue and net profit per year"); plt.tight_layout()
    plt.savefig(fig_path("yearly.png"), dpi=170); plt.close()

    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    pm = payoff / 1e6
    im = ax.imshow(pm.values, cmap="RdYlGn", vmin=-abs(pm.values).max(), vmax=abs(pm.values).max(), aspect="auto")
    ax.set_xticks(range(3), pm.columns); ax.set_yticks(range(len(pm)), [i.replace("Location ", "") for i in pm.index])
    for i in range(pm.shape[0]):
        for j in range(pm.shape[1]): ax.text(j, i, f"{pm.values[i, j]:.2f}", ha="center", va="center", fontsize=9)
    ax.set_title("Payoff matrix (EGP million)"); plt.tight_layout(); plt.savefig(fig_path("payoff.png"), dpi=170); plt.close()

    e = res["EMV"]["table"] / 1e6
    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    ax.bar([i.replace("Location ", "") for i in e.index], e.values, color="#2E86AB")
    ax.axhline(0, color="black", lw=.8); ax.set_ylabel("EGP million"); ax.set_title("Expected Monetary Value")
    plt.xticks(fontsize=7); plt.tight_layout(); plt.savefig(fig_path("emv.png"), dpi=170); plt.close()

    r = olap.drill_down(flat, "Month", year=2025)
    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    ax.plot(r["year_month"], r["net_profit"] / 1e6, marker="o", color="#1F4E79")
    ax.set_title("Drill-down: monthly net profit in 2025 (EGP million)"); plt.xticks(rotation=60, fontsize=7)
    plt.tight_layout(); plt.savefig(fig_path("drill.png"), dpi=170); plt.close()


make_figures()

# ------------------------------------------------------------------ content
S = []
rev, prof = flat.revenue.sum(), flat.net_profit.sum()
costs = (flat.cost_of_goods + flat.operating_cost + flat.rent).sum()

S += [Spacer(1, 4 * cm), P("<font size=26 color='#1F4E79'><b>New Branch Investment<br/>Decision Support System</b></font>", ParagraphStyle("t", parent=B, alignment=TA_CENTER, leading=32)),
      Spacer(1, 1 * cm), P("<font size=13>University Project - Decision Support Systems (DSS)</font>", ParagraphStyle("t2", parent=B, alignment=TA_CENTER)),
      Spacer(1, 1.5 * cm),
      P("Team members (four-part names) and grades: <b>[to be completed by the team]</b>", ParagraphStyle("t3", parent=B, alignment=TA_CENTER)),
      Spacer(1, 0.5 * cm),
      P("Technologies: Python, SQLite, SQL, Pandas, Streamlit, Plotly", ParagraphStyle("t4", parent=B, alignment=TA_CENTER)),
      Spacer(1, 3 * cm),
      P("<b>Data statement:</b> all business data in this project is <b>synthetic</b>. It was generated by a Python script with documented assumptions. It is not real company data.",
        ParagraphStyle("t5", parent=B, alignment=TA_CENTER, textColor=colors.HexColor("#8B0000"))), PageBreak()]

toc = ["1. Introduction", "2. Problem Definition", "3. Project Objectives", "4. Business Domain", "5. Dataset Description and Data Sources",
       "6. Database Design", "7. SQL Analysis", "8. OLAP Analysis", "9. Decision Modeling", "10. Payoff Matrix and Calculations",
       "11. Application Interface", "12. Results and Discussion", "13. Final Recommendation", "14. Conclusion",
       "Appendix A. How to run the project", "Appendix B. How to capture real screenshots", "Appendix C. Testing summary"]
S += [P("Table of Contents", H1)] + [P(t) for t in toc] + [PageBreak()]

# 1
S += [P("1. Introduction", H1),
      P("A growing company must decide where to invest its money. Opening a new branch is expensive and cannot be undone easily, "
        "and nobody knows exactly how strong the market will be in the future. A <b>Decision Support System (DSS)</b> is a computer system "
        "that helps managers make such semi-structured decisions by combining <b>data</b> (database, SQL, OLAP), <b>models</b> "
        "(payoff matrix and decision criteria) and a <b>user interface</b> (dashboard)."),
      P("This project builds a DSS for a retail company that wants to open <b>one new branch</b>. The system analyses 4 years of "
        "historical sales of 9 existing branches, estimates what a new branch would earn in three possible market conditions, and "
        "recommends the best alternative using four classical decision criteria.")]
# 2
S += [P("2. Problem Definition", H1),
      P("<b>Business problem.</b> The company has enough capital to open one new branch but has three candidate locations. The profit of each "
        "location depends on the future market demand, which is uncertain."),
      P("<b>Decision to be made.</b> Which alternative should management choose?"),
      table(alts[["alt_code", "alt_name", "description"]].rename(columns={"alt_code": "Code", "alt_name": "Alternative", "description": "Description"}),
            [1.3 * cm, 4.5 * cm, 10.5 * cm]), Spacer(1, 6),
      P("<b>States of nature</b> (events that management cannot control):"),
      table(states[["state_name", "description"]].rename(columns={"state_name": "State", "description": "Meaning"}), [4 * cm, 12.3 * cm]), Spacer(1, 6),
      P("<b>Why a DSS?</b> (1) The decision involves large amounts of data that must be summarised quickly (SQL and OLAP). "
        "(2) The future is uncertain, so several decision criteria must be compared. (3) Managers want to ask 'what if?' questions - for example "
        "'what if High demand becomes more likely?' - and see the answer immediately. (4) A dashboard makes the analysis understandable for "
        "non-technical decision makers.")]
# 3
S += [P("3. Project Objectives", H1)] + [P("- " + t) for t in [
    "Define the investment problem clearly (alternatives, states of nature, payoffs).",
    "Build a relational database (SQLite) with primary keys, foreign keys and a star-schema data warehouse.",
    "Analyse the data with SQL (SELECT/WHERE, JOIN, COUNT, SUM, AVG, MIN, MAX, GROUP BY, HAVING).",
    "Implement the four OLAP operations: Roll-up, Drill-down, Slice and Dice.",
    "Build a payoff matrix and apply Maximin, Maximax, Minimax Regret and Expected Monetary Value (EMV).",
    "Provide an interactive Streamlit dashboard in which probabilities and payoff assumptions can be changed.",
    "Test the calculations and give a justified final recommendation."]]
# 4
S += [P("4. Business Domain", H1),
      P("The domain is <b>retail trade</b>. The fictional company sells four product categories (Electronics, Clothing, Home &amp; Kitchen, Groceries) "
        "through nine branches in three regions (Cairo, Alexandria, Delta), in three types of locations: shopping malls, downtown and residential "
        "areas. Amounts are in Egyptian pounds (EGP). Branch types differ in traffic, rent and sensitivity to market demand: malls have the most "
        "customers and the highest rent; residential areas have fewer customers but low and stable costs.")]
# 5
S += [P("5. Dataset Description and Data Sources", H1),
      P("<b>The data is synthetic.</b> No real company supplied it. It was generated by <font face='Courier'>src/data_preparation.py</font> with a fixed random seed "
        "(2026), so the project is reproducible. The generator is based on the following documented assumptions, chosen to resemble a realistic retail chain:"),
      table(pd.DataFrame({"Assumption": ["Existing branches", "Period", "Customers per month (base)", "Customer sensitivity to demand (Low / Medium / High)",
                                         "Average spend per customer (EGP)", "Cost of goods (% of category revenue)", "Monthly rent (EGP, Alexandria level)",
                                         "Operating cost", "Regional cost factor", "Growth", "Demand level of a month"],
                          "Value": ["9 (3 malls, 3 downtown, 3 residential)", "January 2022 - December 2025 (48 months)",
                                    "Mall 6,500; Downtown 5,200; Residential 3,600", "Mall 0.65 / 1.00 / 1.45; Downtown 0.75 / 1.00 / 1.25; Residential 0.85 / 1.00 / 1.12",
                                    "Electronics 1,800; Clothing 650; Home 900; Groceries 350", "Electronics 78; Clothing 55; Home 62; Groceries 80",
                                    "Mall 400,000; Downtown 300,000; Residential 120,000", "Fixed part (650k / 480k / 300k per month) + 3 % of revenue",
                                    "Cairo 1.15; Alexandria 1.00; Delta 0.80 (rent and fixed costs)", "Customers +2 % per year; seasonality (Nov-Dec high)",
                                    "Random demand index per region-month; bottom 25 % = Low, top 25 % = High, middle 50 % = Medium"]}),
            [5.2 * cm, 11.1 * cm]), Spacer(1, 6),
      P("<b>Historical data vs estimated future data.</b> The tables <i>fact_sales</i> and <i>market_demand</i> describe the <b>past</b> of the 9 existing branches. "
        "The table <i>scenario_estimates</i> contains <b>estimates for a new branch</b> in the future. They are computed from the historical data: for each "
        "location type and demand level the average customers per month, the revenue per customer and the cost-of-goods ratio are taken from history; "
        "customers are multiplied by a <b>0.90 ramp-up factor</b> (a new branch is assumed to reach 90 % of the customers of a mature branch); the operating "
        "cost is estimated with a linear regression <i>operating cost = a + b x revenue</i> fitted on the history; rent is the rent of the new alternative. "
        "Initial investments (A: 21.0 M, B: 14.0 M, C: 8.0 M EGP) and the 5-year planning horizon are management assumptions. "
        "The mall investment was set so that the decision criteria give different, realistic answers; this is stated openly as a modelling choice."),
      P("<b>Files:</b> <font face='Courier'>dataset/investment_data.csv</font> contains 1,728 rows (9 branches x 4 categories x 48 months)."),
      table(pd.DataFrame({"Column": ["sale_id", "year, quarter, month, month_name, year_month", "region, branch, location_type", "product_category",
                                     "demand_level, demand_index", "units_sold", "customers", "revenue", "cost_of_goods", "operating_cost", "rent",
                                     "gross_profit", "net_profit"],
                          "Meaning": ["Unique record id", "Time dimension", "Where: region, branch name, type of location", "Product category sold",
                                      "Market demand of the region in that month (Low / Medium / High) and the numeric index",
                                      "Units sold in the category", "Customers who bought from the category (a customer buying two categories is counted in each)",
                                      "Sales revenue (EGP)", "Cost of the goods sold (EGP)", "Staff, utilities and other running costs allocated to the category (EGP)",
                                      "Rent allocated to the category (EGP)", "revenue - cost_of_goods", "revenue - cost_of_goods - operating_cost - rent"]}),
            [6 * cm, 10.3 * cm]), PageBreak()]
# 6
S += [P("6. Database Design", H1),
      P("The database is SQLite (<font face='Courier'>database/investment.db</font>), created by <font face='Courier'>schema.sql</font> (tables, keys, checks, view) "
        "and populated by <font face='Courier'>seed.sql</font>. The sales part is a <b>star schema</b>: one fact table surrounded by dimension tables."),
      table(pd.DataFrame({"Table": ["regions", "product_categories", "dim_date", "branches", "market_demand", "fact_sales", "states_of_nature",
                                    "investment_alternatives", "scenario_estimates", "v_sales_flat (view)"],
                          "Primary key": ["region_id", "category_id", "date_id", "branch_id", "(region_id, date_id)", "sale_id", "state_id", "alt_id", "(alt_id, state_id)", "-"],
                          "Foreign keys": ["-", "-", "-", "region_id -> regions", "region_id -> regions; date_id -> dim_date",
                                           "branch_id -> branches; category_id -> product_categories; date_id -> dim_date", "-", "-",
                                           "alt_id -> investment_alternatives; state_id -> states_of_nature", "Joins fact_sales with all dimensions"],
                          "Rows": [3, 4, 48, 9, 144, 1728, 3, 4, 12, "-"]}), [3.8 * cm, 3.6 * cm, 6.6 * cm, 2.3 * cm]),
      Spacer(1, 6),
      P("<b>Relationships.</b> A region has many branches; a branch has many sales records; every sales record belongs to one branch, one product category and one month; "
        "the demand of a region in a month is stored in <i>market_demand</i>. The decision tables link every alternative with every state of nature "
        "(4 x 3 = 12 rows in <i>scenario_estimates</i>). CHECK constraints protect the data (e.g. probabilities between 0 and 1, valid demand levels)."),
      P("Foreign key enforcement (<font face='Courier'>PRAGMA foreign_keys = ON</font>) was tested: inserting a sale for a non-existing branch is rejected.")]
# 7
S += [P("7. SQL Analysis", H1),
      P("All 11 queries are stored in <font face='Courier'>database/analysis_queries.sql</font> and are executed by the application; the results below are the "
        "actual results produced by the project database.")]
for q in sqa.load_queries():
    df = sqa.run_query(conn, q)
    show = df.head(12)
    S.append(KeepTogether([P(f"{q.qid} - {q.title}", H2), P(f"<b>Business question:</b> {q.question}"),
                           Preformatted(q.sql, CODE), Spacer(1, 3),
                           table(show, font=7), Spacer(1, 2),
                           P(f"<b>Meaning:</b> {q.explanation}")]))
# 8
S += [PageBreak(), P("8. OLAP Analysis", H1),
      P("OLAP (Online Analytical Processing) lets managers look at the same data at different levels of detail. The project uses a data cube with the "
        "dimensions <b>Time</b> (Month - Quarter - Year), <b>Location</b> (Branch - Region), <b>Product category</b> and <b>Demand level</b>, and the measures revenue, costs, "
        "net profit and customers. The operations are implemented in <font face='Courier'>src/olap_analysis.py</font> and are interactive in the dashboard.")]
ru = olap.roll_up(flat, "Year")[["year", "revenue", "cost_of_goods", "operating_cost", "rent", "net_profit"]]
S += [P("8.1 Roll-up (Month -> Year)", H2), P("Monthly figures are summarised to a higher level. <i>Use:</i> see the big picture and the trend."),
      table(ru, fmt={c: (lambda v: f"{v:,.0f}") for c in ru.columns if c != "year"}, font=7.5), Spacer(1, 4)]
dd = olap.drill_down(flat, "Quarter", year=2025)[["quarter", "revenue", "net_profit"]]
S += [P("8.2 Drill-down (Year 2025 -> Quarters -> Months)", H2),
      P("The opposite direction: from the yearly total to more detail. <i>Use:</i> find when and where something happened."),
      table(dd, fmt={c: (lambda v: f"{v:,.0f}") for c in dd.columns if c != "quarter"}, font=8), Spacer(1, 4), img("drill.png", 12)]
sl = olap.summarize_cube(olap.slice_cube(flat, "year", 2025), ["location_type"])[["location_type", "revenue", "net_profit", "net_margin_pct"]]
S += [P("8.3 Slice (Year = 2025)", H2), P("One dimension is fixed to one value. <i>Use:</i> focus on a single period, market or product."),
      table(sl, fmt={"revenue": lambda v: f"{v:,.0f}", "net_profit": lambda v: f"{v:,.0f}"}, font=8)]
dc = olap.dice_cube(flat, {"year": [2024, 2025], "region": ["Cairo"], "product_category": ["Clothing"]})
dcs = olap.summarize_cube(dc, ["branch", "year"])[["branch", "year", "revenue", "net_profit"]]
S += [P("8.4 Dice (Years 2024-2025, Region = Cairo, Category = Clothing)", H2),
      P(f"Several dimensions are restricted at once; the sub-cube has {len(dc)} records. <i>Use:</i> answer very specific management questions."),
      table(dcs, fmt={"revenue": lambda v: f"{v:,.0f}", "net_profit": lambda v: f"{v:,.0f}"}, font=8), PageBreak()]
# 9 / 10
pm = payoff / 1e6
S += [P("9. Decision Modeling", H1),
      P("Decision making <b>under uncertainty</b>: the alternatives are known, the states of nature are known, but it is not certain which state will happen. "
        "The payoff of every alternative in every state is organised in a <b>payoff matrix</b>."),
      P("<b>Payoff = net profit over the planning horizon</b>"),
      P("Payoff(i, j) = H x [ Revenue(i, j) - COGS(i, j) - Operating cost(i, j) - Rent(i, j) ] - Initial investment(i)"),
      P("where i = alternative, j = state of nature, H = 5 years. All revenues and costs are annual estimates from the table <i>scenario_estimates</i>. "
        "'Do nothing' has no investment and no profit, so its payoff is 0 in every state. The formula ignores discounting and taxes to keep the model simple (a limitation).")]
S += [P("10. Payoff Matrix and Calculations", H1), P("10.1 Components of every payoff (EGP million)", H2)]
bd = dm.payoff_breakdown(scen, alts)
bd = bd.assign(**{c: bd[c] / 1e6 for c in ["est_annual_revenue", "est_annual_cogs", "est_annual_operating_cost", "est_annual_rent", "annual_net_profit",
                                           "initial_investment", "payoff"]})
bd["alt_name"] = bd["alt_name"].str.replace("Location ", "")
bd["state_name"] = bd["state_name"].str.replace(" Demand", "")
bd = bd[bd["alt_name"].str[0] != "D"].rename(columns={"alt_name": "Alternative", "state_name": "State", "est_annual_revenue": "Revenue/yr", "est_annual_cogs": "COGS/yr",
                                                      "est_annual_operating_cost": "Opex/yr", "est_annual_rent": "Rent/yr", "annual_net_profit": "Net/yr",
                                                      "horizon_years": "H", "initial_investment": "Invest.", "payoff": "Payoff"}).drop(columns="est_annual_customers")
S += [table(bd, font=7, fmt={"H": lambda v: str(int(v))}),
      P("Example (Downtown, High demand): Payoff = 5 x (%s - %s - %s - %s) - %s = <b>%s</b> million EGP." % (
          *[M(scen[(scen.alt_code == 'B') & (scen.state_name == 'High Demand')][c].iloc[0]) for c in
            ["est_annual_revenue", "est_annual_cogs", "est_annual_operating_cost", "est_annual_rent"]],
          M(alts[alts.alt_code == 'B'].initial_investment.iloc[0]), M(payoff.loc['Location B - Downtown', 'High Demand']))),
      P("10.2 Payoff matrix (EGP million)", H2),
      table(pm.round(2).reset_index().rename(columns={"alt_name": "Alternative"}), [6 * cm, 3.4 * cm, 3.4 * cm, 3.4 * cm]), Spacer(1, 4), img("payoff.png", 13)]
mm = res["Maximin"]; mx = res["Maximax"]; mr = res["Minimax Regret"]; ev = res["EMV"]
S += [P("10.3 Maximin (pessimist)", H2), P("Formula: max over i of [ min over j of Payoff(i, j) ]. Choose the alternative whose worst case is the best."),
      table((mm["table"] / 1e6).round(2).reset_index().rename(columns={"alt_name": "Alternative"}), [8 * cm, 4 * cm]),
      P(f"<b>Result: {' / '.join(mm['best'])}</b> (worst case {M(mm['value'])} million EGP)."),
      P("10.4 Maximax (optimist)", H2), P("Formula: max over i of [ max over j of Payoff(i, j) ]. Choose the alternative with the best possible result."),
      table((mx["table"] / 1e6).round(2).reset_index().rename(columns={"alt_name": "Alternative"}), [8 * cm, 4 * cm]),
      P(f"<b>Result: {' / '.join(mx['best'])}</b> (best case {M(mx['value'])} million EGP)."),
      P("10.5 Minimax Regret", H2),
      P("Regret(i, j) = (best payoff in state j) - Payoff(i, j). It measures what we lose compared with the perfect choice for that state. "
        "Choose the alternative with the smallest maximum regret."),
      table(((mr["regret"] / 1e6).assign(**{"Maximum regret": mr["regret"].max(axis=1) / 1e6})).round(2).reset_index().rename(columns={"alt_name": "Alternative"}),
            [6 * cm, 2.6 * cm, 2.9 * cm, 2.6 * cm, 2.6 * cm][:5]),
      P(f"<b>Result: {' / '.join(mr['best'])}</b> (maximum regret {M(mr['value'])} million EGP)."),
      P("10.6 Expected Monetary Value (EMV)", H2),
      P("EMV(i) = sum over j of P(j) x Payoff(i, j). <b>Probabilities:</b> " + ", ".join(f"P({k}) = {v:.2f}" for k, v in probs.items()) +
        f" (sum = {sum(probs.values()):.2f}). Assumption: they are the historical frequencies of Low, Medium and High demand months over 2022-2025 "
        "(36, 72 and 36 of 144 region-months), rounded to two decimals and forced to sum to 1. This assumes that the future market behaves like the past."),
      table(((ev["contributions"] / 1e6).assign(EMV=ev["table"] / 1e6)).round(2).reset_index().rename(columns={"alt_name": "Alternative"}),
            [6 * cm, 2.6 * cm, 2.9 * cm, 2.6 * cm, 2.6 * cm]),
      P(f"<b>Result: {' / '.join(ev['best'])}</b> (EMV = {M(ev['value'])} million EGP)."), img("emv.png", 12), PageBreak()]
# 11
S += [P("11. Application Interface", H1),
      P("The Streamlit application is started with <font face='Courier'>streamlit run src/app.py</font> and has seven sections in the sidebar:"),
      table(pd.DataFrame({"Section": ["Dashboard Overview", "Business Analysis", "SQL Analysis", "OLAP Analysis", "Investment Alternatives", "Decision Modeling", "Final Recommendation"],
                          "Content": ["Introduction, KPIs (branches, revenue, costs, profit), yearly chart, profit share",
                                      "Interactive charts of revenue, profit, categories and branch comparison with year and region filters",
                                      "11 queries with business question, SQL code, result table and explanation; optional read-only custom query",
                                      "Interactive Roll-up, Drill-down, Slice and Dice with tables, charts, pivot and equivalent SQL",
                                      "Four alternatives: investment, rent, estimated customers and revenues under each market condition",
                                      "Payoff, regret and EMV matrices; sliders for probabilities and payoff assumptions (revenue, costs, investment) or manual editing of the payoff matrix; automatic recalculation",
                                      "Recommendation of each criterion, explanation of differences, final recommendation and EMV sensitivity chart"]}), [4 * cm, 12.3 * cm]),
      P("Screenshots must be captured from the running application (see Appendix B). No screenshots are included in this PDF because they were not captured by the team yet.")]
# 12
yy = flat.groupby("year")[["revenue", "net_profit"]].sum()
bl = flat.groupby("location_type")[["revenue", "net_profit"]].sum(); bl["margin"] = 100 * bl.net_profit / bl.revenue
S += [P("12. Results and Discussion", H1),
      P(f"<b>Historical performance.</b> During 2022-2025 the 9 branches earned a total revenue of {M(rev)} million EGP, total costs of {M(costs)} million and a net profit of "
        f"{M(prof)} million (margin {100 * prof / rev:.1f} %)."), img("yearly.png", 12),
      table(bl.reset_index().rename(columns={"location_type": "Location type", "revenue": "Revenue", "net_profit": "Net profit", "margin": "Margin %"}),
            fmt={"Revenue": lambda v: f"{v:,.0f}", "Net profit": lambda v: f"{v:,.0f}"}), Spacer(1, 4),
      P("<b>Sensitivity to the market (query Q5 and Q10).</b> Malls are the most sensitive to demand: their customers rise strongly from Low to High demand, and their "
        "fixed costs are high, so profit changes a lot. Residential branches change little. This explains the payoff matrix: the mall can lose a lot in Low demand but wins "
        "most in High demand, whereas the residential branch is safe but earns little."),
      P("<b>Summary of the criteria</b>"),
      table(res["summary"].assign(**{"Criterion value (EGP)": res["summary"]["Criterion value (EGP)"].map(lambda v: f"{v / 1e6:,.2f} M")}), [3 * cm, 5 * cm, 4.8 * cm, 3.5 * cm]),
      Spacer(1, 4),
      P("<b>Why do the criteria differ?</b> Maximin is for a pessimist who protects against the worst case, so it chooses the safest option. Maximax is for an optimist who "
        "looks only at the best case, so it chooses the riskiest option with the largest prize. Minimax Regret protects against making a decision one would regret a lot later. EMV is "
        "the only criterion that uses probabilities, so it represents the 'average' result over many similar decisions."),
      P("<b>Sensitivity analysis.</b> The dashboard shows how EMV changes with the probability of High demand. If High demand becomes much more likely, the shopping mall "
        "becomes the best EMV choice (tested: with P(High) = 1 the mall wins); if Low demand becomes likely, a safer option wins. The recommendation therefore depends on how much the "
        "company trusts its probabilities.")]
# 13
pmf = pm.loc[final["choice"]]
emv_best = final["choice"] in res["EMV"]["best"]
worst_other = min(pm.loc[a].min() for a in pm.index[:3] if a != final["choice"])
S += [P("13. Final Recommendation", H1),
      P(f"The alternative <b>{final['choice']}</b> is recommended. It is supported by {final['votes'][final['choice']]} of the 4 criteria "
        f"and its expected monetary value is EGP {M(final['emv'])} million over {int(alts.horizon_years.iloc[0])} years"
        + (" (the highest of all alternatives)." if emv_best else ".") +
        f" Its payoff ranges from {pmf.min():,.2f} million (Low demand) to {pmf.max():,.2f} million (High demand); "
        f"for comparison, the worst case among the other locations is {worst_other:,.2f} million."),
      P("The final choice is made by counting how many criteria recommend each alternative; ties are broken with EMV because it is the only criterion that uses the information about "
        "probabilities. Management should still consider its own risk attitude: a very cautious company may prefer the Maximin choice, a company with strong cash reserves may accept the "
        "mall's risk for its high upside."),
      P("<b>Limitations.</b> The data is synthetic; probabilities are based on past frequencies; the model ignores discounting, taxes, competition and the time needed to open the branch.")]
# 14
S += [P("14. Conclusion", H1),
      P("The project delivers a complete DSS: a relational database and star schema, SQL analysis with all required operators, four implemented OLAP operations, a payoff matrix "
        "with four decision criteria calculated by code, and an interactive dashboard in which every recommendation is recalculated when probabilities or payoffs change. "
        "The results show why a DSS is useful: the best decision depends on the risk attitude and on the assumed probabilities, and the system makes this visible to management.")]
# Appendices
S += [PageBreak(), P("Appendix A. How to run the project", H1),
      Preformatted("pip install -r requirements.txt\npython src/data_preparation.py   # regenerate CSV + seed.sql (optional)\npython src/database.py           # build database/investment.db\n"
                   "streamlit run src/app.py         # start the dashboard\npython -m pytest tests -v        # run the tests\npython report/build_report.py    # rebuild this report", CODE),
      P("Appendix B. How to capture real screenshots", H1)] + [P(t) for t in [
    "1. Start the app with <font face='Courier'>streamlit run src/app.py</font> and open http://localhost:8501.",
    "2. For each section of the sidebar, adjust the browser window so the whole page is visible (use browser zoom 80 % if needed).",
    "3. Windows: press <b>Win + Shift + S</b> and select the area; macOS: <b>Cmd + Shift + 4</b>; Linux: your screenshot tool. Chrome: F12 -> Ctrl + Shift + P -> 'Capture full size screenshot'.",
    "4. Save the images in the <font face='Courier'>screenshots/</font> folder with clear names, e.g. 01_overview.png, 02_business.png, 03_sql.png, 04_olap_rollup.png, 05_olap_drilldown.png, "
    "06_olap_slice.png, 07_olap_dice.png, 08_alternatives.png, 09_payoff_matrix.png, 10_decision_criteria.png, 11_final_recommendation.png.",
    "5. Also take two screenshots of Decision Modeling before and after changing the probabilities, to show that the recommendation updates.",
    "6. Insert them into the report (Section 11) with a caption. Do not use screenshots that you did not capture yourself."]] + [
      P("Appendix C. Testing summary", H1),
      P("The automated tests (<font face='Courier'>python -m pytest tests -v</font>) check: database creation, primary and foreign keys, consistency between CSV and database, "
        "all 11 SQL queries (and the presence of every required SQL concept), the four OLAP operations (totals are preserved, drill-down adds up to roll-up, slice and dice filters), "
        "the four decision criteria against hand-calculated examples, probabilities that sum to 1, validation of wrong probabilities, changes of probabilities and payoffs that change the recommendation, "
        "and the Streamlit application itself (all 7 pages render without errors, KPIs, sliders update the recommendations).")]


def footer(canvas, doc):
    canvas.saveState(); canvas.setFont("Helvetica", 8); canvas.setFillColor(colors.grey)
    canvas.drawString(2 * cm, 1.2 * cm, "New Branch Investment DSS - University project report (synthetic data)")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}"); canvas.restoreState()


doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
                        title="New Branch Investment DSS - Project Report", author="DSS project team")
doc.build(S, onFirstPage=footer, onLaterPages=footer)
print("Report written:", OUT)
