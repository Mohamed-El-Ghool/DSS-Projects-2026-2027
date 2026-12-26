"""Tests run on the real built artefacts (simulated data). They are built once if missing."""
from __future__ import annotations

import subprocess
import sys

import pytest

from src.config import DATABASE_URL, ROOT
from src.etl.db import get_engine, is_ready
from src.models import registry


@pytest.fixture(scope="session", autouse=True)
def built():
    if not (ROOT / "data" / "raw" / "hourly_demand.csv").exists() or not is_ready(get_engine()) or registry.latest_version() is None:
        subprocess.check_call([sys.executable, "run.py", "all"], cwd=ROOT)
    return DATABASE_URL


@pytest.fixture(scope="session")
def engine(built):
    return get_engine()


@pytest.fixture(scope="session")
def predictor(engine):
    from src.models.predict import Predictor
    return Predictor(engine)
