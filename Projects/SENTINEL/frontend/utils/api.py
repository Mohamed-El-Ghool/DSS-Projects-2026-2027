"""Thin HTTP client for the SENTINEL API. No Streamlit imports so it is unit-testable."""
from __future__ import annotations

import os
from typing import Any

import httpx

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
PREFIX = "/api/v1"


class ApiError(Exception):
    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


def _handle(r: httpx.Response) -> Any:
    if r.status_code >= 400:
        try:
            detail = r.json().get("detail", r.text)
        except Exception:
            detail = r.text
        if isinstance(detail, list):  # FastAPI validation errors
            detail = "; ".join(f"{'.'.join(map(str, d.get('loc', [])[1:]))}: {d.get('msg')}" for d in detail)
        raise ApiError(str(detail), r.status_code)
    if r.headers.get("content-type", "").startswith("application/pdf"):
        return r.content
    return r.json()


def get(path: str, **params) -> Any:
    params = {k: v for k, v in params.items() if v is not None}
    try:
        return _handle(httpx.get(f"{API_URL}{PREFIX}{path}", params=params, timeout=180))
    except httpx.HTTPError as exc:
        raise ApiError(f"Cannot reach the API at {API_URL}. Start it with `python run.py api`. ({type(exc).__name__})") from exc


def post(path: str, payload: dict) -> Any:
    try:
        return _handle(httpx.post(f"{API_URL}{PREFIX}{path}", json=payload, timeout=300))
    except httpx.HTTPError as exc:
        raise ApiError(f"Cannot reach the API at {API_URL}. Start it with `python run.py api`. ({type(exc).__name__})") from exc
