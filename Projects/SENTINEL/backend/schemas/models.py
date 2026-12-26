"""Pydantic request/response schemas."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator

WeatherName = Literal["None", "Heatwave", "Cold snap", "Heavy rain", "Snowstorm"]
Mode = Literal["assumption", "reforecast"]


class ScenarioParams(BaseModel):
    resources: int = Field(60, ge=0, le=10000, description="Simulated response units available")
    availability_pct: float = Field(100, gt=0, le=100, description="Share of units actually available")
    growth_pct: float = Field(0, ge=-90, le=300, description="Demand growth applied to the forecast")
    weather: WeatherName = "None"
    mode: Mode = Field("assumption", description="assumption: fixed ML prediction x multiplier; reforecast: ML re-predicts with scenario weather")
    day: int = Field(1, ge=1, le=14, description="Planning day = forecast horizon step")
    regional: dict[str, float] | None = Field(None, description="area_code -> demand multiplier (0..5)")
    probs: dict[str, float] | None = Field(None, description="Override state probabilities {S1,S2,S3}; must sum to 1")
    min_units: int = Field(1, ge=0, le=100)
    hurwicz_alpha: float = Field(0.5, ge=0, le=1)

    @field_validator("regional")
    @classmethod
    def _regional(cls, v):
        if v and any(m < 0 or m > 5 for m in v.values()):
            raise ValueError("regional multipliers must be between 0 and 5")
        return v

    @model_validator(mode="after")
    def _probs(self):
        if self.probs is not None:
            if set(self.probs) != {"S1", "S2", "S3"}:
                raise ValueError("probs must have exactly the keys S1, S2, S3")
            if any(p < 0 for p in self.probs.values()) or abs(sum(self.probs.values()) - 1) > 1e-6:
                raise ValueError("probabilities must be non-negative and sum to 1")
        return self


class DecisionRequest(ScenarioParams):
    save_as: str | None = Field(None, max_length=120, description="If set, the run is stored as a named scenario")


class OptimizeRequest(ScenarioParams):
    alpha: float = Field(1.0, ge=0, le=10)
    beta: float = Field(0.5, ge=0, le=10)
    kappa: float = Field(0.5, ge=0, le=1)
    mu: float = Field(0.5, ge=0, le=10)


class WhatIfRequest(BaseModel):
    baseline: ScenarioParams = ScenarioParams()
    scenario: ScenarioParams
    save_as: str | None = Field(None, max_length=120)


class HealthResponse(BaseModel):
    status: str
    database_ready: bool
    model_version: str | None
    data_kind: str | None
    data_period: list[str] | None = None


class LocationOut(BaseModel):
    area_code: str
    name: str
    borough: str
    population: int | None
    pop_density: float | None
    latitude: float | None
    longitude: float | None
    source: str


class ForecastRow(BaseModel):
    date: str
    area_code: str
    borough: str | None
    forecast: float
    lower: float
    upper: float
    risk_class: str
    p_high: float


class ForecastResponse(BaseModel):
    kind: Literal["model_prediction"] = "model_prediction"
    model: str
    model_version: str
    horizon: int
    weather_scenario: str
    interval_note: str
    rows: list[ForecastRow]
    city_total: dict[str, float]


class RiskRow(BaseModel):
    area_code: str
    name: str
    borough: str | None
    latitude: float | None
    longitude: float | None
    forecast: float
    risk_class: str
    p_low: float
    p_normal: float
    p_high: float
    cluster: str | None = None


class RiskResponse(BaseModel):
    date: str
    rows: list[RiskRow]
    thresholds: dict[str, Any]


class ErrorResponse(BaseModel):
    detail: str
