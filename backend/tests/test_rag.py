"""RAG utilities tests."""

from __future__ import annotations

import pytest

from app.config import get_settings
from app.rag.chunker import chunk_note
from app.rag.retriever import RagRetriever


def test_chunker_splits_headings():
    """Chunker returns non-empty windows."""

    text = "# Intro\nHello\n\n# Details\n" + ("word " * 600)
    chunks = chunk_note(text)
    assert len(chunks) >= 1


@pytest.mark.asyncio
async def test_memory_retrieval():
    """Vectors stored in memory can be queried."""

    settings = get_settings()
    rag = RagRetriever(settings)
    await rag.upsert_note_chunks(
        note_id="n1",
        user_id="u1",
        created_at="2026-05-13T00:00:00Z",
        chunks=["hello world meeting notes"],
    )
    hits = await rag.retrieve("meeting", user_id="u1", top_k=3)
    assert hits
