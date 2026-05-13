"""Telemetry aggregation and broadcasting."""

from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass
from typing import Any

from app.services.ws_manager import WebSocketManager


@dataclass
class RequestSample:
    """Single observed workflow completion."""

    ts: float
    duration_ms: float
    ok: bool


class TelemetryService:
    """Collect metrics and emit structured WS events."""

    def __init__(self, ws_manager: WebSocketManager, retention_seconds: int = 900) -> None:
        self._ws = ws_manager
        self._retention = retention_seconds
        self._samples: deque[RequestSample] = deque(maxlen=5000)

    async def _emit(self, event_type: str, payload: dict[str, Any]) -> None:
        """Mirror telemetry on WebSocket fan-out."""

        await self._ws.broadcast({"type": event_type, **payload})

    async def emit_workflow_started(self, workflow_id: str, intent: str | None) -> None:
        """Broadcast workflow.started."""

        await self._emit(
            "workflow.started",
            {"workflow_id": workflow_id, "intent": intent, "timestamp": time.time()},
        )
