"""Email inbox fixtures shared by MCP + agents."""

from __future__ import annotations

from typing import Any

_INBOX: list[dict[str, Any]] = [
    {
        "id": "mail-1",
        "subject": "Customer escalation",
        "body": "Can someone review ticket #442 today?",
        "unread": True,
    },
]


def list_inbox() -> list[dict[str, Any]]:
    """Return inbox snapshot."""

    return list(_INBOX)
