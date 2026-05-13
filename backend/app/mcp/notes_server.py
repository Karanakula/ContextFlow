"""Notes MCP server."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime

from mcp.server.fastmcp import FastMCP

from app.deps import note_repository, obtain_rag_retriever
from app.mcp.base import MCPServerBase
from app.mcp.notes_tools import MemoryNotesAdapter
from app.models.note import Note


class NotesMCPServer(MCPServerBase):
    """Expose notes CRUD + semantic search."""

    name = "cortexflow-notes"

    def register(self, app: FastMCP) -> None:
        """Register MCP handlers."""

        @app.tool()
        async def list_notes(limit: int = 20) -> str:
            """List notes from persistence."""

            repo = note_repository()
            notes = await repo.query()
            slim = [n.model_dump(mode="json") for n in notes[:limit]]
            return json.dumps(slim)

        @app.tool()
        async def get_note(note_id: str) -> str:
            """Fetch a note."""

            repo = note_repository()
            note = await repo.get(note_id)
            return json.dumps(note.model_dump(mode="json") if note else {})

        @app.tool()
        async def create_note(title: str, body: str, user_id: str = "default") -> str:
            """Create note metadata record (embedding handled elsewhere)."""

            repo = note_repository()
            note = Note(
                id=str(uuid.uuid4()),
                title=title,
                body=body,
                user_id=user_id,
                created_at=datetime.now(UTC),
                updated_at=datetime.now(UTC),
            )
            await repo.put(note)
            return json.dumps(note.model_dump(mode="json"))

        @app.tool()
        async def search_notes(query: str, user_id: str = "default") -> str:
            """Semantic answer using shared retriever."""

            repo = note_repository()
            rag = obtain_rag_retriever()
            adapter = MemoryNotesAdapter(repo, rag)
            payload = await adapter.search_with_rag(query, user_id)
            return json.dumps(payload)

        @app.resource("notes://recent")
        def recent_resource() -> str:
            """Recent notes overview."""

            return "Recent notes: invoke list_notes for structured results."

        @app.prompt()
        def capture_prompt(topic: str) -> str:
            """Guidance for capturing structured notes."""

            return f"Capture meeting insights about {topic} with decisions and owners."


def main() -> None:
    """Launch stdio MCP server."""

    server = NotesMCPServer()
    app = server.build()
    app.run()


if __name__ == "__main__":
    main()
