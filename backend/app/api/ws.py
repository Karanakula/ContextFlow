"""WebSocket stream."""

from __future__ import annotations

import uuid

import structlog.contextvars
from fastapi import APIRouter, WebSocket

from app.deps import get_ws_manager

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    """Broadcast telemetry JSON payloads."""

    structlog.contextvars.bind_contextvars(client_id=str(uuid.uuid4()))
    manager = get_ws_manager()
    await manager.connect(websocket)
