"""Model storage: models/<version>/ holds joblib artefacts + metadata.json; models/LATEST points at the active version."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib

from src.config import MODELS_DIR


def new_version() -> str:
    return "v" + datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")


def save(version: str, artefacts: dict, metadata: dict) -> Path:
    d = MODELS_DIR / version
    d.mkdir(parents=True, exist_ok=True)
    for name, obj in artefacts.items():
        joblib.dump(obj, d / f"{name}.joblib")
    (d / "metadata.json").write_text(json.dumps(metadata, indent=2, default=str))
    (MODELS_DIR / "LATEST").write_text(version)
    return d


def latest_version() -> str | None:
    p = MODELS_DIR / "LATEST"
    return p.read_text().strip() if p.exists() else None


def load_artefacts(version: str | None = None) -> dict:
    version = version or latest_version()
    if not version:
        raise FileNotFoundError("No trained model found. Run: python run.py train")
    d = MODELS_DIR / version
    arts = {p.stem: joblib.load(p) for p in d.glob("*.joblib")}
    arts["metadata"] = json.loads((d / "metadata.json").read_text())
    return arts
