"""Central configuration. Everything tunable lives here or in environment variables."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
DATA_EXTERNAL = ROOT / "data" / "external"
MODELS_DIR = ROOT / "models"
DATABASE_DIR = ROOT / "database"

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_PROCESSED / 'sentinel.db'}")
API_URL = os.getenv("API_URL", "http://localhost:8000")
DEMO_SEED = int(os.getenv("DEMO_SEED", "42"))

# ---- Decision science assumptions (all documented in docs/assumptions.md) ----
BASE_RESOURCES = 60            # simulated response units in the baseline scenario
TARGET_UTILIZATION = 0.85      # capacity/unit calibrated so normal demand uses 85% of capacity at BASE_RESOURCES
STATE_LOW_THRESHOLD = 0.93     # day ratio < 0.93 -> S1 Low (ratio = citywide day total vs its local trend, weekday-adjusted)
STATE_HIGH_THRESHOLD = 1.07    # day ratio > 1.07 -> S3 High
UTILITY_WEIGHTS = {"coverage": 0.50, "worst_area": 0.30, "utilization": 0.20}
MIN_UNITS_PER_AREA = 1
HIGH_SEVERITY_MAX_LEVEL = 3    # EMS severity levels 1..3 treated as "high" (assumption, see docs)
STATIC_BASELINE_DAYS = 60      # A1 static plan = demand shares of the first N days of history

ALTERNATIVES = {
    "A1": "Static Allocation",
    "A2": "Equal Allocation",
    "A3": "Demand-Based Allocation",
    "A4": "Risk-Based Optimized Allocation",
}
STATES = {"S1": "Low Demand", "S2": "Normal Demand", "S3": "High Demand"}

WEATHER_SCENARIOS = {
    # name: (tmax_c override, tmin_c override, prcp_mm override, assumption multiplier)
    "None": (None, None, None, 1.00),
    "Heatwave": (35.0, 26.0, 0.0, 1.08),
    "Cold snap": (-8.0, -14.0, 0.0, 1.04),
    "Heavy rain": (18.0, 14.0, 40.0, 1.03),
    "Snowstorm": (-2.0, -7.0, 25.0, 0.97),
}
