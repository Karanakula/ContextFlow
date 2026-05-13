"""Vector index abstraction with Pinecone or in-memory fallback."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any

import numpy as np

from app.config import Settings
from app.logging_config import get_logger

LOG = get_logger(__name__)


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
        """Insert or replace vectors."""

        for rec in records:
            self._records[rec.vector_id] = rec

    async def delete_note(self, note_id: str) -> None:
        """Remove vectors belonging to a note."""

        to_drop = [
            vid
            for vid, rec in self._records.items()
            if rec.metadata.get("note_id") == note_id
        ]
        for vid in to_drop:
            del self._records[vid]

    async def query(
        self,
        vector: list[float],
        top_k: int,
        metadata_filter: dict[str, Any],
    ) -> list[VectorRecord]:
        """Approximate nearest neighbors by brute-force cosine similarity."""

        records_ordered = sorted(self._records.values(), key=lambda r: r.vector_id)
        if not records_ordered:
            return []
        mat = np.array([rec.values for rec in records_ordered], dtype=np.float32)
        q = np.array(vector, dtype=np.float32)
        norms = np.linalg.norm(mat, axis=1) * np.linalg.norm(q)
        norms[norms == 0] = 1e-9
        sims = mat @ q / norms
        scored: list[tuple[float, VectorRecord]] = []
        for score, rec in zip(sims.tolist(), records_ordered, strict=False):
            ok = True
            for fk, fv in metadata_filter.items():
                if rec.metadata.get(fk) != fv:
                    ok = False
                    break
            if ok:
                scored.append(
                    (
                        float(score),
                        VectorRecord(
                            vector_id=rec.vector_id,
                            values=rec.values,
                            metadata=rec.metadata,
                            text=rec.text,
                            score=float(score),
                        ),
                    ),
                )
        scored.sort(key=lambda x: x[0], reverse=True)
        return [rec for _, rec in scored[:top_k]]


class PineconeVectorIndex:
    """Thin Pinecone wrapper executed in threads for async callers."""

    def __init__(self, settings: Settings) -> None:
        from pinecone import Pinecone

        self._index_name = settings.pinecone_index_name
        pc = Pinecone(api_key=settings.pinecone_api_key)
        self._index = pc.Index(self._index_name)

    async def upsert(self, records: list[VectorRecord]) -> None:
        """Upsert embeddings into Pinecone."""

        payload = [
            {
                "id": rec.vector_id,
                "values": rec.values,
                "metadata": {**rec.metadata, "text": rec.text[:8000]},
            }
            for rec in records
        ]

        def _run() -> None:
            self._index.upsert(vectors=payload)

        await asyncio.to_thread(_run)

    async def delete_note(self, note_id: str) -> None:
        """Delete embeddings filtered by note id."""

        def _run() -> None:
            self._index.delete(filter={"note_id": {"$eq": note_id}})

        await asyncio.to_thread(_run)

    async def query(
        self,
        vector: list[float],
        top_k: int,
        metadata_filter: dict[str, Any],
    ) -> list[VectorRecord]:
        """Query Pinecone and map hits to VectorRecord."""

        filt = {k: {"$eq": v} for k, v in metadata_filter.items()}

        def _run():
            return self._index.query(
                vector=vector,
                top_k=top_k,
                filter=filt or None,
                include_metadata=True,
                include_values=True,
            )

        resp = await asyncio.to_thread(_run)
        out: list[VectorRecord] = []
        matches = getattr(resp, "matches", None) or resp.get("matches", [])
        for match in matches:
            md_raw = getattr(match, "metadata", None) or match.get("metadata") or {}
            md = dict(md_raw)
            text = str(md.pop("text", ""))
            vid = str(getattr(match, "id", None) or match.get("id"))
            vals = getattr(match, "values", None) or match.get("values") or []
            score = float(getattr(match, "score", None) or match.get("score") or 0.0)
            out.append(
                VectorRecord(
                    vector_id=vid,
                    values=list(vals),
                    metadata=md,
                    text=text,
                    score=score,
                ),
            )
        return out


def build_vector_index(settings: Settings) -> InMemoryVectorIndex | PineconeVectorIndex:
    """Instantiate Pinecone when configured, otherwise memory index."""

    if settings.pinecone_api_key:
        try:
            return PineconeVectorIndex(settings)
        except Exception as exc:
            LOG.warning("pinecone_init_failed_using_memory", error=str(exc))
    return InMemoryVectorIndex()
