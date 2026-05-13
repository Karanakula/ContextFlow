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
    {
        "id": "mail-2",
        "subject": "Weekly digest",
        "body": "Highlights from marketing.",
        "unread": True,
    },
]


def list_inbox() -> list[dict[str, Any]]:
    """Return inbox snapshot."""

    return list(_INBOX)


def get_email(email_id: str) -> dict[str, Any] | None:
    """Fetch single email."""

    for mail in _INBOX:
        if mail["id"] == email_id:
            return mail
    return None


def draft_reply(email_id: str, body: str) -> dict[str, Any]:
    """Persist draft body without sending."""

    mail = get_email(email_id)
    if mail is None:
        return {"status": "missing"}
    mail["draft"] = body
    return {"status": "draft_saved", "id": email_id}


def send_email(email_id: str) -> dict[str, Any]:
    """Simulate outbound send."""

    mail = get_email(email_id)
    if mail is None:
        return {"status": "missing"}
    mail["unread"] = False
    mail["sent"] = True
    return {"status": "sent_mock", "id": email_id}


def unread_resource() -> str:
    """Human-readable unread listing."""

    rows = [m for m in _INBOX if m.get("unread")]
    return "\n".join(f"{m['id']}: {m['subject']}" for m in rows)
