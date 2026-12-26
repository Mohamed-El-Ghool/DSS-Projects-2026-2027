# Architecture

```mermaid
flowchart TD
  A[NYC EMS / NOAA / Census / simulator] --> B[data/raw canonical CSVs]
  B --> C[Quality gate: src/data/quality.py]
  C --> D[ETL: src/etl/pipeline.py]
  D --> E[(SQL Server star schema<br/>SQLite by default)]
  E --> F[Feature pipeline: src/features]
  F --> G[ML: forecast, risk class, clusters, SHAP]
  G --> H[Decision engine: payoff, criteria, EMV, what-if]
  G --> I[ILP optimizer: PuLP/CBC]
  I --> H
  E --> J
  H --> J[FastAPI backend]
  G --> J
  J --> K[Streamlit UI]
```

## Rules
- `src/` has no UI or HTTP imports. `backend/` only routes, validates and calls `src/`. `frontend/` only talks to the API (`frontend/utils/api.py`).
- Every number on a dashboard comes from a SQL query, a model output or a simulation. Responses carry a `kind` (historical_observation, model_prediction, simulation) and the UI tags them.
- The warehouse is rebuilt by `run_etl` (idempotent). Models live in `models/<version>/`; the API reloads when `models/LATEST` changes.

## Modules
| Path | Role |
|---|---|
| `src/data` | acquisition scripts, simulator, quality checks |
| `src/etl` | table definitions, ETL, OLAP query runner, persistence of scenarios and audit |
| `src/features` | feature engineering, split, climatology |
| `src/models` | training, registry, prediction, SHAP |
| `src/decision` | calibration of states, utility/payoff, criteria, strategies A1-A3, orchestration, what-if |
| `src/optimization` | ILP (A4) |
| `src/visualization` | PDF report |
| `backend/` | FastAPI app, schemas, services |
| `frontend/` | Streamlit app and pages, shared design system |
