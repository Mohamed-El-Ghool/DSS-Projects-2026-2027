# SENTINEL

**AI-Powered Emergency Response & Resource Allocation Decision Support System**

**Team EPSILON (ε)** · Decision Support Systems project · Smart cities / emergency medical services

![Python](https://img.shields.io/badge/Python-3.11%2B-blue) ![FastAPI](https://img.shields.io/badge/API-FastAPI-009688) ![Streamlit](https://img.shields.io/badge/UI-Streamlit-ff4b4b) ![Tests](https://img.shields.io/badge/tests-100%20passed-brightgreen)

> **Academic simulation. Not for real dispatch.** The demo uses simulated data (seed 42, labelled `SIMULATED`, area codes `SIM-xx`).

![SENTINEL dashboard demo](docs/assets/demo.gif)

*Overview → Forecasting → Risk → Allocation → Decision Analysis → What-if*

## Contents
[Problem](#problem) · [Features](#features) · [Architecture](#architecture) · [Quick start](#quick-start) · [Structure](#project-structure) · [Results](#results) · [Data](#data) · [Limitations](#limitations) · [Docs](#documentation) · [Team](#team-epsilon-ε)

## Problem
An emergency service has limited response units and doesn't know tomorrow's demand. SENTINEL answers three questions:

1. **What is likely to happen?** Next-day demand forecast per area.
2. **What should we do?** Four allocation strategies compared under Low, Normal and High demand.
3. **Why?** Maximin, Maximax, Minimax Regret and EMV, plus SHAP for the forecasts.

## Features
- **Data:** star-schema warehouse (SQLite or SQL Server), ETL with a quality gate, SQL views, OLAP (slice, dice, roll-up, drill-down).
- **ML:** seasonal naive, Random Forest and XGBoost forecasts, risk classes, K-Means clusters, SHAP.
- **Decision:** payoff and regret matrices, four criteria (+ Laplace, Hurwicz), EMV sensitivity, ILP optimizer (PuLP/CBC).
- **App:** FastAPI with Swagger, 10-page dark Streamlit dashboard, what-if simulator, PDF report, saved scenarios, audit log, partial Arabic UI (navigation, headings, KPIs).

| Code | Strategy |
|---|---|
| A1 | Static allocation |
| A2 | Equal allocation |
| A3 | Demand-based allocation |
| A4 | Risk-based optimized allocation (ILP) |

## Architecture
```mermaid
flowchart LR
    A[NYC Open Data · NOAA · Census<br/>or simulator] --> B[Python ETL<br/>quality gate]
    B --> C[(Star schema<br/>SQLite / SQL Server)]
    C --> D[ML engine<br/>forecast · risk · clusters]
    D --> E[Decision engine<br/>+ ILP]
    E --> F[FastAPI]
    F --> G[Streamlit]
```
More: [architecture](docs/architecture.md) · [star schema](docs/star_schema.md)

**Stack:** Python, FastAPI, Pydantic, SQLAlchemy, pandas, scikit-learn, XGBoost, SHAP, PuLP (`<3`, newer versions changed the API), Streamlit, Plotly, Folium, ReportLab, pytest, ruff.

## Quick start
Use Python 3.11 or 3.12.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py start                # first run builds data and models
```
- Dashboard: http://localhost:8501
- API docs: http://localhost:8000/docs
- Stop with `Ctrl+C`. Settings are optional: copy `.env.example` to `.env`.

| Command | Does |
|---|---|
| `python run.py all` | Simulate data, build the database, train models |
| `python run.py start` | Run API + dashboard (builds first if needed) |
| `python run.py api` / `app` | Run one of them (the app needs the API) |
| `python run.py etl` / `train` | Rebuild the database / retrain |
| `python run.py demo` | Print the full demo scenario without the UI |
| `pytest -q` | Run the 100 tests |

## Project structure
```text
SENTINEL/
├── backend/              FastAPI app
│   ├── api/              data, ML and decision routes
│   ├── schemas/          request/response models
│   └── services/         business logic and queries
├── frontend/             Streamlit dashboard
│   ├── pages/            10 pages
│   ├── components/       shared UI
│   └── utils/            API client, i18n
├── src/
│   ├── data/             simulator, downloaders, quality checks
│   ├── etl/              tables, pipeline, OLAP
│   ├── features/         feature engineering
│   ├── models/           training, prediction, registry
│   ├── decision/         payoff, criteria, what-if
│   ├── optimization/     ILP allocator
│   ├── visualization/    PDF report
│   └── config.py         weights, thresholds, units
├── database/             schema, staging, views, OLAP SQL
├── data/                 raw, processed, external
├── models/               trained artefacts
├── notebooks/            walkthrough
├── tests/                100 tests
├── docs/                 report, slides, guides
├── scripts/              demo, Arabic PDF builder
├── .github/workflows/    CI (ruff, build, tests)
├── docker-compose.yml    SQL Server 2022
├── requirements.txt
└── run.py                single entry point
```

## API
Base path `/api/v1`. Full list in Swagger.

| Method | Endpoints |
|---|---|
| GET | `/health` `/incidents/summary` `/locations` `/forecast` `/risk/areas` `/decision/payoff-matrix` `/models/metrics` `/models/explain` `/olap/{name}` `/data/quality` `/scenarios` `/audit` |
| POST | `/decision/analyze` `/decision/report` `/allocation/optimize` `/simulation/what-if` |

## Decision method
- Utility: `U = 100 × (0.5 coverage + 0.3 worst-area coverage + 0.2 utilization)`
- States of nature come from historical citywide demand ratios; probabilities are historical frequencies.
- A4 is an integer program. Ties are broken by EMV.

Details: [assumptions](docs/assumptions.md)

## Results
Simulated data, seed 42. These do **not** describe real NYC demand.

| Forecast (test: 15 Sep to 31 Dec 2023) | WAPE (lower is better) |
|---|---|
| **XGBoost** | **0.084** |
| Random Forest | 0.087 |
| Seasonal naive | 0.108 |

| At 60 units | A1 | A2 | A3 | A4 |
|---|---|---|---|---|
| Expected unserved incidents/day | 20 | 176 | 7 | **5** |

- All four criteria choose **A4**.
- With 45 units and +30% demand, A4 is still recommended (payoffs 78.6 / 72.3 / 66.9 for Low / Normal / High).
- States: Low 17.8%, Normal 65.1%, High 17.1%.
- **Weak spots:** risk classifier (High recall 0.42, macro F1 0.38) and clustering (k = 5, silhouette 0.29).

## Data
The demo has 12 zones, 2022 to 2023, about 3.26 million simulated incidents.

| Real source (optional) | Used for |
|---|---|
| [NYC EMS Incident Dispatch](https://data.cityofnewyork.us/d/76xm-jjuj) | demand, call type, severity, response time |
| [NOAA Climate Data Online](https://www.ncei.noaa.gov/cdo-web/) | temperature, rain, snow |
| [US Census ACS + Gazetteer](https://data.census.gov/) | population, area, centroids |

<details>
<summary><b>Load real NYC data</b> (not tested)</summary>

Needs internet and a NOAA token. An NYC app token (`SOCRATA_APP_TOKEN`) and `CENSUS_API_KEY` are optional.

```bash
python run.py schema      # check NYC column names first
python -m src.data.acquire_ems --start 2022-01-01 --end 2024-01-01
NOAA_CDO_TOKEN=... python -m src.data.acquire_weather --start 2022-01-01 --end 2023-12-31
python -m src.data.acquire_census
python run.py etl && python run.py train
```
If `schema` reports `MISSING expected columns`, edit `COLUMNS` in `src/data/acquire_ems.py`. Real data has about 200 ZIP areas, so you need more units (minimum 1 per area).
</details>

<details>
<summary><b>Use SQL Server instead of SQLite</b> (not tested)</summary>

1. `docker compose up -d` and install ODBC Driver 18.
2. Create an empty database named `SentinelDW`.
3. Set in `.env`:
   `DATABASE_URL=mssql+pyodbc://sa:YourStrong!Passw0rd@localhost:1433/SentinelDW?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes`
4. `python run.py etl`
</details>

<details>
<summary><b>Troubleshooting</b></summary>

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` | Activate the venv and install requirements |
| `pyodbc` fails to install | Remove it from requirements if you don't use SQL Server |
| "API not reachable" | Start `python run.py api`; check `API_URL` in `.env` |
| "Optimization not possible" | Add units; you need at least 1 per area |
| Port 8000 in use | `uvicorn backend.main:app --port 8010` and set `API_URL` to match |
| Build errors on Python 3.13+ | Use 3.11 or 3.12 |
</details>

## Limitations
- All shipped results come from simulated data.
- The real-data scripts and the SQL Server path have not been run.
- Risk classification and clustering are weak.
- Arabic covers only navigation, headings and KPIs.
- SHAP explains the model, not cause and effect.

## Documentation
| File | Content |
|---|---|
| [User guide](docs/user_guide.md) | How to use each page |
| [Arabic guide](docs/SENTINEL_Arabic_Guide.pdf) | Full guide with Q&A |
| [Project report](docs/project_report.md) | Academic report |
| [Data dictionary](docs/data_dictionary.md) · [Feasibility](docs/feasibility_report.md) | Data and phase 1 |
| [Demo script](docs/demo_script.md) | Live demo steps |
| [Test report](docs/test_report.md) | What is and isn't tested |
| [Presentation](docs/SENTINEL_Presentation.pptx) | Slides |

## Team EPSILON (ε)
| Member | Role |
|---|---|
| Ammar Abdelkabir AbdelQader | Data engineering, SQL, star schema, OLAP, ETL |
| Yahya Ashref Abdelmoniam | EDA, features, forecasting, risk classifier, SHAP |
| Mostafa Shaban | Decision science, payoff, criteria, EMV, ILP |
| Mohamed Hany | FastAPI, validation, database integration, backend tests |
| Abdelrahman Rady | Streamlit, charts, what-if UI, integration tests, docs |
