"""Notes helpers shared between FastAPI + MCP."""

from __future__ import annotations

from typing import Any, Protocol

from app.models.note import Note


class NotesBackend(Protocol):
    """Minimal protocol for listing notes."""

    async def search_with_rag(self, query: str, user_id: str) -> dict[str, Any]:
        """Execute semantic answer path."""

    async def recent_notes(self, limit: int = 5) -> list[Note]:
        """Return recent notes."""


class MemoryNotesAdapter:
    """Adapter bridging repositories without circular imports."""

    def __init__(self, repo: Any, rag: Any) -> None:
        self._repo = repo
        self._rag = rag

    async def search_with_rag(self, query: str, user_id: str) -> dict[str, Any]:
        """Answer question via retrieved chunks."""

        hits = await self._rag.retrieve(query=query, user_id=user_id, top_k=5)
        citations = [
            {"note_id": h["note_id"], "chunk_index": h["chunk_index"], "score": h["score"]}
            for h in hits
        ]
        snippet_lines = "\n".join(f"[{h['note_id']}#{h['chunk_index']}] {h['text']}" for h in hits)
        answer = (
            "Based on retrieved notes:\n"
            + snippet_lines[:4000]
            + "\n(Synthesize further with GPT in orchestrator path.)"
        )
        return {"answer": answer, "citations": citations}

    async def recent_notes(self, limit: int = 5) -> list[Note]:
        """Return recent notes."""

        notes = await self._repo.query()
        return notes[:limit]
