# DepositPilot — A Decision Support System for Bank Deposit Campaign Targeting

**Project title (AR):** DepositPilot — نظام دعم قرار لاستهداف حملات الودائع البنكية
**Course:** Decision Support Systems (DSS) — 2026/2027

> **Team members — fill before submitting.** Replace the placeholders with the
> team's full Arabic names and seat numbers.

| # | Full name (Arabic) | Student ID |
|---|--------------------|------------|
| 1 | انس محمود عبدالحكيم محمود | … |
| 2 | مروان علاءالدين محمد انور | … |
| 3 | مروان عبدالرحمن محمد عبدالرحمن | … |
| 4 | عبدالعزيز طارق عثمان محمد | … |

**Run video (max 5 minutes):** `<add the video file or link here>`

---

## 1. Business problem

A Portuguese retail bank runs outbound telemarketing campaigns to sell **term
deposits**. In the historical campaign stored in this project the bank made
**41,188 calls and only 11.27% of them ended in a subscription** (4,640
subscriptions). Every call costs agent time and phone line, so most of the
budget is spent on customers who will say no.

The bank has to decide, before the next campaign:

> **Which customers should we call, through which channel, and how many times —
> given that we do not know what the economy will do during the campaign?**

That is the decision this DSS supports. It is not a prediction problem: the
question is which *policy* to follow, and each policy pays off differently
depending on the economic conditions of the campaign period.

## 2. Data source

| Item | Value |
|------|-------|
| Dataset | Bank Marketing (`bank-additional-full.csv`) |
| Provider | UCI Machine Learning Repository, dataset 222 |
| Page | https://archive.ics.uci.edu/dataset/222/bank-marketing |
| Direct download | https://archive.ics.uci.edu/static/public/222/bank+marketing.zip |
| Rows × columns | 41,188 × 21 |
| Missing values | none (`unknown` is a real answer category, not a NULL) |
| Period | May 2008 – November 2010, Portuguese bank, phone campaigns |
| Target | `y` — did the client subscribe to a term deposit (yes / no) |

The zip contains a nested `bank-additional.zip`; the file used is
`bank-additional/bank-additional-full.csv` (semicolon-separated). A copy is
already in `dataset/`, and `database/load_data.py` re-downloads it if it is
missing.

**Attributes** (all 21): `age`, `job`, `marital`, `education`, `default`,
`housing`, `loan` (customer profile); `contact`, `month`, `day_of_week`,
`duration`, `campaign`, `pdays`, `previous`, `poutcome` (this and previous
campaign); `emp.var.rate`, `cons.price.idx`, `cons.conf.idx`, `euribor3m`,
`nr.employed` (macro-economic indicators); `y` (outcome).

Two columns carry the decision-relevant signal:
* `poutcome` — the outcome of the previous campaign (`success` customers
  responded at **65.1%**, customers with no history at **8.8%**).
* `contact` — the channel: `cellular` converts at **14.7%**, `telephone` at
  **5.2%**.

## 3. The decision model

**Alternatives**

| | Policy | Why it is on the table |
|---|--------|------------------------|
| A1 | Call everyone, as today | The status quo: 41,188 calls, 11.27% response |
| A2 | Call past subscribers + students + retirees | Highest-response segments: 65.1% (past success), 31.4% (students), 25.2% (retired) |
| A3 | Mobile channel only, at most 2 attempts | Cellular 14.7% vs landline 5.2%; more than 2 attempts lowers the response rate (11.5% at 2 calls, 5.5% at 6+) |

**States of nature** — the economic environment for deposits during the campaign,
read from the data itself (`euribor3m` by call, range 0.634 – 5.045):

| State | Definition used here | Measured conversion in the data |
|-------|----------------------|--------------------------------|
| Favourable | `euribor3m` < 2.0 | 24.46% (13,498 calls) |
| Neutral | 2.0 ≤ `euribor3m` < 4.5 | 5.05% (3,603 calls) |
| Unfavourable | `euribor3m` ≥ 4.5 | 4.80% (24,087 calls) |

The last two bands are almost equal (5.05% vs 4.80%). Response collapses once the
Euribor passes about 2.0 and then stays flat, so the ordering of the neutral and
unfavourable states comes from deposit-rate economics (a high Euribor means the
customer can get a better return elsewhere), not from a visible difference in
the data. The report says this explicitly.

**Payoff matrix** — expected annual net profit, **thousands of euros per 1,000
customers targeted**:

| | Favourable | Neutral | Unfavourable |
|---|---|---|---|
| A1 Call everyone | 9 | 6 | 2 |
| A2 Target segments | 14 | 10 | 5 |
| A3 Mobile, ≤2 attempts | 11 | 9 | 7 |

Every cell comes from `profit = 150 × conversion − 4 × attempts`, with €150
annual margin per converted deposit and €4 per call attempt. The conversion
rates behind the cells are stated in `src/payoff.py` and in section 5 of the
report, together with the reason they are lower than the measured rates
(selection bias: a segment chosen on the same data that measures it looks better
than it will perform).

**Criteria** (all recomputed in code, `src/payoff.py`, and re-checked by
`python src/payoff.py`):

| Criterion | Result | Value |
|-----------|--------|-------|
| Maximin | A3 | worst case 7 |
| Maximax | A2 | best case 14 |
| Minimax Regret | A2 | max regret 2 |
| EMV (0.30 / 0.40 / 0.30) | A2 | 9.7 (A3 9.0, A1 5.7) |

**Recommendation:** run **A2** — target past subscribers, students and retirees
through the mobile channel. It wins on EMV, on Maximax and on Minimax Regret;
A3 is the fallback only if the bank refuses to accept any downside risk.

## 4. Features of the system

* **Real database** — two tables in DuckDB (file-based, no server):
  `campaign` (41,188 call rows) and `macro` (10 month rows), joined on `month`
  with a real foreign key.
* **SQL analysis** (`database/queries.sql`, 14 statements) — SELECT/WHERE, JOIN,
  aggregate functions, GROUP BY + HAVING, and a measured comparison of the three
  alternatives. Every result is printed to `database/query_results.md`.
* **OLAP** — roll-up (month → quarter → all, with `GROUPING()`), drill-down
  (job class → job → education), slice (`contact = 'cellular'`), dice
  (months × previous outcome).
* **Decision model** — payoff matrix with its arithmetic, regret matrix, the four
  criteria, and a sensitivity analysis that recomputes everything as the
  probability of each economic state changes.
* **Timing measurement** (`src/timing_parts.py`, Lab 3) — every pipeline part
  instrumented with `perf_counter`, median of 7 runs, a share table and the
  Amdahl ceiling. Results in `analysis/timing_results.md`: the whole run is
  0.1451 s, `data.load` is 44.3% of it, the Amdahl ceiling for that part is
  1.80x, and caching the load gives a measured 1.80x.
* **Data-quality report** (`database/data_quality.sql`, `src/data_quality.py`,
  Lab 4) — 18 checks over the six defect classes (validity, completeness,
  consistency, units, uniqueness, leakage). Results in
  `database/data_quality_results.md`, with the honest findings kept in
  (4,110 rows where `pdays = 999` but `poutcome` is a real value; 8,597
  `default = unknown`; 12 fully duplicated calls; `duration` leaks the label).
* **Decision tree + the accuracy trap** (`src/mining.py`, Lab 5) — depth-3
  `DecisionTreeClassifier` against the lazy "always no" baseline. The baseline
  scores 88.7% accuracy with 0 recall; the tree scores 90.1% accuracy and finds
  19.1% of the subscribers. Results in `analysis/mining_results.md`.
* **Streamlit interface** (`src/app.py`) — six tabs: Overview, Segments &
  alternatives, OLAP, Decision model, Sensitivity, Data & method. Filters for
  month, job, contact channel, previous outcome and attempts.
* **Report** (`report/report_ar.docx`) — the seven required parts in Arabic,
  RTL, with the tables and the arithmetic. PDF copy next to it.
* **Presentation** (`presentation/`) — 16 slides, Arabic RTL, .pptx and .pdf.

## 5. How to run

```bash
# 1. install
pip install -r requirements.txt

# 2. build the database (reads dataset/bank-additional-full.csv,
#    downloads it from UCI if it is missing)
python database/load_data.py

# 3. check the SQL / OLAP queries (prints every result table,
#    and writes database/query_results.md)
python database/run_queries.py > database/query_results.md

# 4. check the decision model arithmetic
python src/payoff.py

# 5. start the interface
streamlit run src/app.py

# 6. data-quality report over the loaded database (Lab 4)
python src/data_quality.py > database/data_quality_results.md

# 7. timing per pipeline part + Amdahl ceiling (Lab 3)
python src/timing_parts.py > analysis/timing_results.md

# 8. decision tree vs the lazy baseline (Lab 5)
python src/mining.py > analysis/mining_results.md

# 9. rebuild the report from the live database (optional)
python report/build_report.py
```

Python 3.10+ is required. Nothing else to install or configure: DuckDB is a
single file, no database server.

## 6. Folder structure

```text
DepositPilot-DSS/
├── README.md
├── requirements.txt
├── Deliverables_EN.docx             the course's seven-section deliverables document
├── Deliverables_EN.pdf              same document as PDF
├── dataset/
│   └── bank-additional-full.csv     raw UCI data (41,188 × 21)
├── database/
│   ├── schema.sql                   the two tables + indexes + foreign key
│   ├── load_data.py                 download → clean → load
│   ├── bank_dss.duckdb              built database (created by load_data.py)
│   ├── queries.sql                  SQL analysis + OLAP, numbered and commented
│   ├── run_queries.py               runs every statement and prints the results
│   ├── query_results.md             output of all 14 statements
│   ├── data_quality.sql             18 data-quality checks, six defect classes
│   └── data_quality_results.md      output of all 18 checks
├── analysis/
│   ├── timing_results.md            per-part timing, shares, Amdahl ceiling
│   └── mining_results.md            decision tree vs the lazy baseline
├── src/
│   ├── payoff.py                    payoff matrix, criteria, sensitivity
│   ├── timing_parts.py              instruments each part and times it
│   ├── data_quality.py              runs data_quality.sql, writes the report
│   ├── mining.py                    depth-3 tree, baseline, recall, leakage run
│   └── app.py                       Streamlit decision support interface
├── report/
│   ├── report_ar.docx               the written report (Arabic, RTL)
│   ├── report_ar.pdf                same report as PDF
│   ├── build_report.py              generates the report from the live database
│   ├── content_ar.py                report text, part 1
│   ├── content_ar_part2.py          report text, part 2
│   └── screenshots/                 the interface screenshots used in the report
└── presentation/
    ├── DSS_Bank_Telemarketing_Presentation.pptx
    └── DSS_Bank_Telemarketing_Presentation.pdf
```

## 7. Deliverables map (course requirements → files)

| Requirement | Where |
|---|---|
| 1. Problem definition | README §1 and §3, report §1 |
| 2. Dataset and database | `dataset/`, `database/schema.sql`, `database/load_data.py` |
| 3. SQL analysis (SELECT/WHERE, JOIN, aggregates, GROUP BY/HAVING) | `database/queries.sql` Q1–Q5, `database/query_results.md` |
| 4. OLAP (roll-up, drill-down, slice, dice) | `database/queries.sql` Q6–Q9, app OLAP tab |
| 5. Decision modeling (payoff matrix, Maximin, Maximax, Minimax Regret, EMV) | `src/payoff.py`, app Decision tab, report §5 |
| 6. Decision support interface | `src/app.py` (six tabs) |
| 7. Results and recommendations | report §7, app Decision/Sensitivity tabs, `presentation/` |
| Lab 2 — four clauses of a DSS | report §1.6, deck slide 12 |
| Lab 3 — instrument, share, Amdahl | `src/timing_parts.py`, `analysis/timing_results.md`, report §8 |
| Lab 4 — six defect classes, one DQ report | `database/data_quality.sql`, `src/data_quality.py`, report §9 |
| Lab 5 — OLAP + mining, accuracy trap | `database/queries.sql` Q6–Q9, `src/mining.py`, report §10 |
| Source code | `src/`, `database/` |
| Screenshots | `report/screenshots/` |
| Presentation | `presentation/` |
| The seven-section deliverables document | `Deliverables_EN.docx` (and `.pdf`) at the folder root |

## 8. Verified results

Run on the real dataset:

* loader: `campaign` 41,188 rows, `macro` 10 rows, 0 calls without a matching
  month, conversion 11.2654%;
* `database/run_queries.py`: 14 statements, all executed, all returned rows
  (Q4 job table: retired 25.23% on 1,720 calls vs blue-collar 6.89% on 9,254);
* `src/payoff.py`: matrix rebuilt from the assumptions matches every cell;
  Maximin A3 (7), Maximax A2 (14), Minimax Regret A2 (2), EMV A2 9.7;
* Streamlit app: started and rendered with the full dataset in all six tabs;
* `src/timing_parts.py`: total 0.1451 s (median of 7), `data.load` 44.3%,
  `data.sql_14_queries` 35.6%, Amdahl ceiling 1.80x, cached run 0.0808 s
  = 1.80x measured;
* `src/data_quality.py`: 18 checks, 0 crashes; the findings above are the real
  numbers, not cleaned up;
* `src/mining.py`: lazy baseline 88.74% accuracy / 0.000 recall; depth-3 tree
  90.12% accuracy / 0.191 recall / 0.737 precision on 12,357 held-out rows.
