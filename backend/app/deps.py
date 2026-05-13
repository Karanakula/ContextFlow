"""Dependency injection helpers."""

from __future__ import annotations

from app.services.telemetry_service import TelemetryService
from app.services.ws_manager import WebSocketManager

_ws_manager = WebSocketManager()
_telemetry = TelemetryService(_ws_manager)


def get_ws_manager() -> WebSocketManager:
    """Return shared websocket manager."""

    return _ws_manager


def get_telemetry_service() -> TelemetryService:
    """Return shared telemetry service."""

    return _telemetry
