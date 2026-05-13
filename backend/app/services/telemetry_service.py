"""Telemetry aggregation and broadcasting."""

from __future__ import annotations

import statistics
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
    """Collect metrics, emit structured WS events, expose aggregates."""

    def __init__(self, ws_manager: WebSocketManager, retention_seconds: int = 900) -> None:
        self._ws = ws_manager
        self._retention = retention_seconds
        self._samples: deque[RequestSample] = deque(maxlen=5000)

    async def emit_workflow_started(self, workflow_id: str, intent: str | None) -> None:
        """Broadcast workflow.started."""

        await self._emit(
            "workflow.started",
            {"workflow_id": workflow_id, "intent": intent, "timestamp": time.time()},
        )

    async def emit_node_entered(self, workflow_id: str, node: str) -> None:
        """Broadcast workflow.node_entered."""

        await self._emit(
            "workflow.node_entered",
            {"workflow_id": workflow_id, "node": node, "timestamp": time.time()},
        )

    async def emit_node_completed(
        self,
        workflow_id: str,
        node: str,
        duration_ms: float,
        tokens: int | None,
    ) -> None:
        """Broadcast workflow.node_completed."""

        await self._emit(
            "workflow.node_completed",
            {
                "workflow_id": workflow_id,
                "node": node,
                "duration_ms": duration_ms,
                "tokens": tokens,
                "timestamp": time.time(),
            },
        )

    async def emit_workflow_completed(
        self,
        workflow_id: str,
        result: dict[str, Any],
        total_duration_ms: float,
    ) -> None:
        """Broadcast workflow.completed."""

        await self._emit(
            "workflow.completed",
            {
                "workflow_id": workflow_id,
                "result": result,
                "total_duration_ms": total_duration_ms,
                "timestamp": time.time(),
            },
        )

    async def emit_workflow_error(
        self,
        workflow_id: str,
        node: str | None,
        error: str,
    ) -> None:
        """Broadcast workflow.error."""

        await self._emit(
            "workflow.error",
            {"workflow_id": workflow_id, "node": node, "error": error, "timestamp": time.time()},
        )

    async def record_request(self, duration_ms: float, ok: bool) -> None:
        """Store rolling statistics samples."""

        self._samples.append(RequestSample(ts=time.time(), duration_ms=duration_ms, ok=ok))

    def snapshot_series(self) -> dict[str, Any]:
        """Return chart-friendly buckets for the last 15 minutes."""

        now = time.time()
        bucket_count = 15
        bucket_seconds = 60
        labels: list[str] = []
        rpm: list[float] = []
        avg_lat: list[float] = []
        p95_lat: list[float] = []
        errs: list[float] = []
        window_start = now - bucket_count * bucket_seconds
        recent = [s for s in self._samples if s.ts >= window_start]
        for i in range(bucket_count):
            end = now - (bucket_count - 1 - i) * bucket_seconds
            start = end - bucket_seconds
            labels.append(time.strftime("%H:%M", time.localtime(end)))
            bucket_samples = [s for s in recent if start <= s.ts < end]
            rpm.append(float(len(bucket_samples)))
            durations = [s.duration_ms for s in bucket_samples]
            avg_lat.append(statistics.mean(durations) if durations else 0.0)
            p95_lat.append(_percentile(durations, 95) if durations else 0.0)
            if bucket_samples:
                fail_rate = sum(1 for s in bucket_samples if not s.ok) / len(bucket_samples)
            else:
                fail_rate = 0.0
            errs.append(fail_rate)
        return {
            "labels": labels,
            "requests_per_minute": rpm,
            "avg_latency_ms": avg_lat,
            "p95_latency_ms": p95_lat,
            "error_rate": errs,
        }

    async def _emit(self, event_type: str, payload: dict[str, Any]) -> None:
        """Mirror telemetry on WebSocket fan-out."""

        await self._ws.broadcast({"type": event_type, **payload})


def _percentile(values: list[float], pct: float) -> float:
    """Compute percentile without numpy."""

    if not values:
        return 0.0
    ordered = sorted(values)
    k = (len(ordered) - 1) * (pct / 100.0)
    f = int(k)
    c = min(f + 1, len(ordered) - 1)
    if f == c:
        return float(ordered[int(k)])
    return float(ordered[f] + (ordered[c] - ordered[f]) * (k - f))
