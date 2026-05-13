"""Semantic retrieval with metadata filtering."""

from __future__ import annotations

from typing import Any

from app.config import Settings
from app.rag.embedder import Embedder
from app.rag.pinecone_client import VectorRecord, build_vector_index


class RagRetriever:
    """Embed queries and retrieve grounded chunks."""

    def __init__(self, settings: Settings, vector_index=None) -> None:
        self._embedder = Embedder(settings)
        self._index = vector_index or build_vector_index(settings)

    async def upsert_note_chunks(
        self,
        note_id: str,
        user_id: str,
        created_at: str,
        chunks: list[str],
    ) -> None:
        """Embed chunks and store vectors."""

        if not chunks:
            return
        vectors = await self._embedder.embed_texts(chunks)
        records: list[VectorRecord] = []
        for idx, (vec, text) in enumerate(zip(vectors, chunks, strict=False)):
            records.append(
                VectorRecord(
                    vector_id=f"{note_id}:{idx}",
                    values=vec,
                    metadata={
                        "note_id": note_id,
                        "user_id": user_id,
                        "created_at": created_at,
                        "chunk_index": idx,
                    },
                    text=text,
                ),
            )
        await self._index.upsert(records)

    async def delete_note_vectors(self, note_id: str) -> None:
        """Remove vectors for a deleted note."""

        await self._index.delete_note(note_id)

    async def retrieve(
        self,
        query: str,
        user_id: str,
        top_k: int = 5,
    ) -> list[dict[str, Any]]:
        """Return scored chunks with citations."""

        vector = await self._embedder.embed_query(query)
        hits = await self._index.query(vector, top_k=top_k, metadata_filter={"user_id": user_id})
        results: list[dict[str, Any]] = []
        for hit in hits:
            results.append(
                {
                    "note_id": hit.metadata.get("note_id"),
                    "chunk_index": hit.metadata.get("chunk_index"),
                    "text": hit.text,
                    "score": hit.score,
                },
            )
        return results
