"""Shared state for the API: engine, predictor cache, small helpers. Business logic stays in src/."""
from __future__ import annotations

import threading

import pandas as pd

from src.etl.db import get_engine, is_ready, read_sql
from src.models import registry
from src.models.predict import Predictor

_lock = threading.Lock()
_cache: dict = {}


def engine():
    return get_engine()


def predictor() -> Predictor:
    ver = registry.latest_version()
    if ver is None:
        raise FileNotFoundError("No trained model found. Run `python run.py train`.")
    with _lock:
        if _cache.get("version") != ver:
            _cache["pred"] = Predictor(engine(), ver)
            _cache["version"] = ver
            _cache["meta"] = read_sql("SELECT AreaCode, AreaName, Borough, Latitude, Longitude, Population, PopDensity, Source FROM DimLocation", engine=engine())
        return _cache["pred"]


def locations_df() -> pd.DataFrame:
    predictor()
    return _cache["meta"]


def area_meta() -> pd.DataFrame:
    m = locations_df().rename(columns={"AreaCode": "area_code", "Borough": "borough"}).set_index("area_code")
    return m


def reset_cache() -> None:
    with _lock:
        _cache.clear()


def db_ready() -> bool:
    return is_ready(engine())
