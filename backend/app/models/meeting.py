"""Meeting scheduling schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field


class MeetingEntities(BaseModel):
    """Entities extracted from natural-language scheduling text."""

    attendees: list[str] = Field(default_factory=list)
    duration_minutes: int = 30
    topic: str = ""
    time_constraints: str = ""


class MeetingProposal(BaseModel):
    """Proposed calendar slot with invite copy."""

    slot_label: str
    start_iso: str
    end_iso: str
    invite_text: str
