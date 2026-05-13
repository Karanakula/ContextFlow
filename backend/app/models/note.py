"""Note models for CRUD and RAG."""

from __future__ import annotations

from datetime import UTC, datetime

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    """Return current UTC timestamp."""

    return datetime.now(UTC)


class Note(BaseModel):
    """User-authored note stored in SQLite/Dynamo."""

    id: str
    title: str = ""
    body: str = ""
    user_id: str = "default"
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class NoteChunkMeta(BaseModel):
    """Metadata stored alongside vectors."""

    note_id: str
    user_id: str
    created_at: str
    chunk_index: int
