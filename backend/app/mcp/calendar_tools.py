"""Calendar primitives backing MCP servers and scheduling."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any


def seed_events() -> list[dict[str, Any]]:
    """Produce deterministic mock events."""

    base = datetime(2026, 5, 13, tzinfo=UTC)
    return [
        {
            "id": "evt-1",
            "title": "Stand-up",
            "start": base.replace(hour=15, minute=0).isoformat(),
            "end": base.replace(hour=15, minute=30).isoformat(),
        },
    ]


_EVENTS: list[dict[str, Any]] = seed_events()
