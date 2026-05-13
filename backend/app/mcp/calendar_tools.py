"""Calendar primitives backing MCP servers and scheduling."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from app.models.meeting import MeetingEntities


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
        {
            "id": "evt-2",
            "title": "Deep work",
            "start": base.replace(hour=16, minute=0).isoformat(),
            "end": base.replace(hour=17, minute=30).isoformat(),
        },
    ]


_EVENTS: list[dict[str, Any]] = seed_events()


def list_events(day: str = "today") -> list[dict[str, Any]]:
    """Return events visible for the requested day."""

    return list(_EVENTS)


def find_free_slot(day_hint: str, duration_minutes: int) -> dict[str, Any]:
    """Locate next pseudo-available slot after last seeded meeting."""

    last_end = max(datetime.fromisoformat(ev["end"]) for ev in _EVENTS)
    start = last_end + timedelta(minutes=15)
    end = start + timedelta(minutes=duration_minutes)
    return {
        "label": f"{day_hint} opening",
        "start": start.isoformat(),
        "end": end.isoformat(),
        "duration_minutes": duration_minutes,
    }


def create_event(title: str, start_iso: str, end_iso: str) -> dict[str, Any]:
    """Append an event to in-memory calendar."""

    evt = {"id": f"evt-{len(_EVENTS)+1}", "title": title, "start": start_iso, "end": end_iso}
    _EVENTS.append(evt)
    return evt


def propose_slot_text(entities: MeetingEntities, slot: dict[str, Any]) -> str:
    """Render invite-ready copy."""

    attendees = ", ".join(entities.attendees) if entities.attendees else "Team"
    topic = entities.topic or "Discussion"
    return (
        f"Invite: {topic}\nWhen: {slot['start']} – {slot['end']}\n"
        f"Attendees: {attendees}\nAgenda: Align on next steps from user request."
    )


def events_today_resource() -> str:
    """Serialize today's events for MCP resources."""

    return "\n".join(f"{e['title']} | {e['start']} -> {e['end']}" for e in _EVENTS)
