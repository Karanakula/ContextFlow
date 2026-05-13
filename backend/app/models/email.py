"""Email-related schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field


class EmailMessage(BaseModel):
    """Inbound email payload."""

    subject: str = ""
    body: str = ""


class EmailTriageResult(BaseModel):
    """Structured email triage agent output."""

    classification: str = Field(description="urgent|follow_up|newsletter|spam|other")
    suggested_reply: str = ""
    confidence: float = Field(ge=0.0, le=1.0)
