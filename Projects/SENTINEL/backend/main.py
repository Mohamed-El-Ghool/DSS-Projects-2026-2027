"""SENTINEL API. Run: uvicorn backend.main:app --reload   Docs: http://localhost:8000/docs"""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.api import data, decision, ml

app = FastAPI(
    title="SENTINEL API",
    version="1.0.0",
    description=("AI-powered emergency response & resource allocation decision support (ACADEMIC SIMULATION). "
                 "Not an operational dispatch system. Responses label data as historical_observation, model_prediction or simulation."),
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(data.router, prefix="/api/v1")
app.include_router(ml.router, prefix="/api/v1")
app.include_router(decision.router, prefix="/api/v1")


@app.exception_handler(ValueError)
async def value_error(_: Request, exc: ValueError):
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.exception_handler(KeyError)
async def key_error(_: Request, exc: KeyError):
    return JSONResponse(status_code=404, content={"detail": f"Not found: {exc}"})


@app.exception_handler(FileNotFoundError)
async def no_model(_: Request, exc: FileNotFoundError):
    return JSONResponse(status_code=503, content={"detail": str(exc)})


@app.exception_handler(Exception)
async def unhandled(_: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"detail": f"Internal error: {type(exc).__name__}"})
