"""Notes API."""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Response, status
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from app.agents import prompts
from app.config import Settings, get_settings
from app.deps import get_note_repository, obtain_rag_retriever
from app.models.note import Note
from app.rag.chunker import chunk_note
from app.repositories.base import Repository

router = APIRouter(prefix="/notes", tags=["notes"])


class NotePayload(BaseModel):
    """Create/update payload."""

    title: str = ""
    body: str = ""
    user_id: str = "default"


class NoteSearch(BaseModel):
    """Semantic search body."""

    query: str = Field(min_length=1)
    user_id: str = "default"


async def _embed_note(note_id: str, settings: Settings) -> None:
    """Chunk + embed note asynchronously."""

    from app.deps import note_repository

    repo = note_repository(settings)
    rag = obtain_rag_retriever()
    note = await repo.get(note_id)
    if note is None:
        return
    chunks = chunk_note(note.body)
    await rag.upsert_note_chunks(
        note.id,
        note.user_id,
        note.updated_at.isoformat(),
        chunks,
    )


@router.get("")
async def list_notes(
    repo: Annotated[Repository[Note], Depends(get_note_repository)],
    limit: int = 50,
) -> list[dict[str, Any]]:
    """List notes."""

    rows = await repo.query()
    return [n.model_dump(mode="json") for n in rows[:limit]]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_note(
    body: NotePayload,
    repo: Annotated[Repository[Note], Depends(get_note_repository)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, Any]:
    """Create note and queue embeddings."""

    note = Note(
        id=str(uuid.uuid4()),
        title=body.title,
        body=body.body,
        user_id=body.user_id,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    await repo.put(note)
    asyncio.create_task(_embed_note(note.id, settings))
    return note.model_dump(mode="json")


@router.get("/{note_id}")
async def read_note(
    note_id: str,
    repo: Annotated[Repository[Note], Depends(get_note_repository)],
) -> dict[str, Any]:
    """Fetch note."""

    note = await repo.get(note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="note_not_found")
    return note.model_dump(mode="json")


@router.put("/{note_id}")
async def update_note(
    note_id: str,
    body: NotePayload,
    repo: Annotated[Repository[Note], Depends(get_note_repository)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, Any]:
    """Update note body/title."""

    note = await repo.get(note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="note_not_found")
    note.title = body.title
    note.body = body.body
    note.user_id = body.user_id
    note.updated_at = datetime.now(UTC)
    await repo.put(note)
    asyncio.create_task(_embed_note(note.id, settings))
    return note.model_dump(mode="json")


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(
    note_id: str,
    repo: Annotated[Repository[Note], Depends(get_note_repository)],
) -> Response:
    """Delete note and embeddings."""

    rag = obtain_rag_retriever()
    await rag.delete_note_vectors(note_id)
    await repo.delete(note_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/search")
async def search_notes(
    body: NoteSearch,
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, Any]:
    """Answer question via RAG."""

    rag = obtain_rag_retriever()
    hits = await rag.retrieve(query=body.query, user_id=body.user_id, top_k=5)
    citations = [
        {"note_id": h["note_id"], "chunk_index": h["chunk_index"], "score": h["score"]}
        for h in hits
    ]
    snippets = "\n".join(f"[{h['note_id']}:{h['chunk_index']}] {h['text']}" for h in hits)
    if not settings.openai_api_key:
        return {"answer": snippets or "No grounded snippets.", "citations": citations}
    llm = ChatOpenAI(model="gpt-4o", temperature=0.1, api_key=settings.openai_api_key)
    prompt = prompts.NOTE_QUERY.format(question=body.query, snippets=snippets)
    resp = await llm.ainvoke(
        [
            SystemMessage(content="Use only supplied snippets."),
            HumanMessage(content=prompt),
        ],
    )
    answer = getattr(resp, "content", str(resp))
    return {"answer": answer, "citations": citations}
