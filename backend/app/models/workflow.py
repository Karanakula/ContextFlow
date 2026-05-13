"""Workflow persistence models."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    """Return current UTC timestamp."""

    return datetime.now(UTC)


class Workflow(BaseModel):
    """Executable workflow record with LangGraph trace."""

    id: str
    status: Literal["pending", "running", "completed", "failed"] = "pending"
    intent: str | None = None
    input_text: str = ""
    trace: list[dict[str, Any]] = Field(default_factory=list)
    result: dict[str, Any] | None = None
    error: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
