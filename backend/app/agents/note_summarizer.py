"""Note summarization + grounded QA."""

from __future__ import annotations

from dataclasses import dataclass

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.agents import prompts
from app.config import Settings
from app.models.note import Note
from app.rag.retriever import RagRetriever
from app.repositories.base import Repository
from app.utils import mocks


@dataclass
class NoteAgentDeps:
    """Collaborators required by note workflows."""

    settings: Settings
    notes: Repository[Note]
    rag: RagRetriever


async def run_note_summarizer(
    deps: NoteAgentDeps,
    user_input: str,
    context: dict[str, object],
) -> tuple[dict[str, object], int]:
    """Summarize a persisted note or answer via RAG."""

    note_id = context.get("note_id")
    user_id = str(context.get("user_id", "default"))
    if note_id:
        note = await deps.notes.get(str(note_id))
        if note is None:
            return {"mode": "summarize", "error": "note_not_found"}, 32
        if not deps.settings.openai_api_key:
            summary = mocks.mock_summary(note.body)
            return {"mode": "summarize", "note_id": note.id, **summary}, 180
        llm = ChatOpenAI(model="gpt-4o", temperature=0.2, api_key=deps.settings.openai_api_key)
        prompt = prompts.NOTE_SUMMARY.format(title=note.title, body=note.body)
        resp = await llm.ainvoke(
            [
                SystemMessage(content="You craft concise executive summaries."),
                HumanMessage(content=prompt),
            ],
        )
        if hasattr(resp, "content"):
            tokens = len(prompt.split()) + len(resp.content.split())
        else:
            tokens = len(prompt.split())
        text = getattr(resp, "content", str(resp))
        return {"mode": "summarize", "note_id": note.id, "summary": text}, tokens

    hits = await deps.rag.retrieve(query=user_input, user_id=user_id, top_k=5)
    snippets = "\n".join(f"[{h['note_id']}:{h['chunk_index']}] {h['text']}" for h in hits)
    if not deps.settings.openai_api_key:
        return {
            "mode": "query",
            "answer": snippets or "No indexed notes yet.",
            "citations": [
                {"note_id": h["note_id"], "chunk_index": h["chunk_index"]} for h in hits
            ],
        }, 120

    llm = ChatOpenAI(model="gpt-4o", temperature=0.1, api_key=deps.settings.openai_api_key)
    prompt = prompts.NOTE_QUERY.format(question=user_input, snippets=snippets)
    resp = await llm.ainvoke(
        [
            SystemMessage(content="Only cite provided snippets."),
            HumanMessage(content=prompt),
        ],
    )
    answer = getattr(resp, "content", str(resp))
    tokens = len(prompt.split()) + len(answer.split())
    return {
        "mode": "query",
        "answer": answer,
        "citations": [{"note_id": h["note_id"], "chunk_index": h["chunk_index"]} for h in hits],
    }, tokens
