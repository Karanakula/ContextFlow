"""WebSocket connection registry with buffered replay."""

from __future__ import annotations

import asyncio
from collections import deque
from dataclasses import dataclass, field
from typing import Any

from fastapi import WebSocket
from starlette.websockets import WebSocketDisconnect


@dataclass
class ClientSession:
    """Per-connection outbound queue."""

    websocket: WebSocket
    queue: asyncio.Queue[dict[str, Any]] = field(default_factory=lambda: asyncio.Queue(maxsize=512))


class WebSocketManager:
    """Tracks subscribers and broadcasts telemetry safely."""

    def __init__(self, history_size: int = 50) -> None:
        self._clients: set[ClientSession] = set()
        self._history: deque[dict[str, Any]] = deque(maxlen=history_size)
        self._lock = asyncio.Lock()

    @property
    def client_count(self) -> int:
        """Return active subscriber count."""

        return len(self._clients)

    async def connect(self, websocket: WebSocket) -> None:
        """Accept socket, enqueue backlog, start drain loop."""

        await websocket.accept()
        session = ClientSession(websocket=websocket)
        async with self._lock:
            self._clients.add(session)
            for evt in list(self._history):
                self._safe_enqueue(session, evt)
        asyncio.create_task(self._drain(session))

    def disconnect(self, session: ClientSession) -> None:
        """Remove a subscriber."""

        self._clients.discard(session)

    def _safe_enqueue(self, session: ClientSession, event: dict[str, Any]) -> None:
        """Non-blocking enqueue that drops on pressure."""

        try:
            session.queue.put_nowait(event)
        except asyncio.QueueFull:
            return

    async def broadcast(self, event: dict[str, Any]) -> None:
        """Fan-out JSON payloads without awaiting slow peers."""

        async with self._lock:
            self._history.append(event)
            sessions = list(self._clients)
        for session in sessions:
            self._safe_enqueue(session, event)

    async def _drain(self, session: ClientSession) -> None:
        """Background sender loop."""

        try:
            while True:
                payload = await session.queue.get()
                await session.websocket.send_json(payload)
        except WebSocketDisconnect:
            self.disconnect(session)
        except Exception:
            self.disconnect(session)
