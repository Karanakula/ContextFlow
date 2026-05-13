"""Telemetry aggregation endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.deps import get_telemetry_service
from app.services.telemetry_service import TelemetryService

router = APIRouter(prefix="/telemetry", tags=["telemetry"])


@router.get("")
async def read_telemetry(
    telemetry: TelemetryService = Depends(get_telemetry_service),
) -> dict[str, object]:
    """Return rolling dashboard metrics."""

    return telemetry.snapshot_series()
