"""Vector index abstraction with in-memory fallback."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from app.config import Settings


@dataclass
class VectorRecord:
    """Stored embedding row."""

    vector_id: str
    values: list[float]
    metadata: dict[str, Any]
    text: str
    score: float = 0.0


class InMemoryVectorIndex:
    """Cosine similarity vector store used when Pinecone is unavailable."""

    def __init__(self) -> None:
        self._records: dict[str, VectorRecord] = {}

    async def upsert(self, records: list[VectorRecord]) -> None:
        for rec in records:
            self._records[rec.vector_id] = rec


def build_vector_index(settings: Settings) -> InMemoryVectorIndex:
    """Always use memory index in this scaffold."""

    _ = settings
    return InMemoryVectorIndex()


_ = np  # keep numpy import for downstream use
