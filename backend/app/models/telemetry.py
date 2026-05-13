"""Telemetry payloads."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class TelemetryEvent(BaseModel):
    """Single telemetry record emitted by agents or API."""

    event_type: str
    payload: dict[str, Any] = Field(default_factory=dict)


class TelemetrySeries(BaseModel):
    """Aggregated telemetry suitable for dashboards."""

    requests_per_minute: list[float] = Field(default_factory=list)
    avg_latency_ms: list[float] = Field(default_factory=list)
    p95_latency_ms: list[float] = Field(default_factory=list)
    error_rate: list[float] = Field(default_factory=list)
    labels: list[str] = Field(default_factory=list)
