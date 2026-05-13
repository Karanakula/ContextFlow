"""Dependency injection helpers."""

from __future__ import annotations

from typing import TYPE_CHECKING

from app.config import Settings, get_settings
from app.database import get_session_factory
from app.models.note import Note
from app.models.workflow import Workflow
from app.rag.pinecone_client import InMemoryVectorIndex, PineconeVectorIndex, build_vector_index
from app.rag.retriever import RagRetriever
from app.repositories.base import Repository
from app.repositories.dynamodb_repo import DynamoDbRepository
from app.repositories.sqlite_repo import SqliteRepository
from app.services.telemetry_service import TelemetryService
from app.services.ws_manager import WebSocketManager

if TYPE_CHECKING:
    from app.services.workflow_service import WorkflowService

_ws_manager = WebSocketManager()
_telemetry = TelemetryService(_ws_manager)
_shared_vector_index: InMemoryVectorIndex | PineconeVectorIndex | None = None
_shared_retriever: RagRetriever | None = None


def get_ws_manager() -> WebSocketManager:
    """Singleton WebSocket fan-out manager."""

    return _ws_manager


def get_telemetry_service() -> TelemetryService:
    """Singleton telemetry recorder."""

    return _telemetry


def obtain_vector_index() -> InMemoryVectorIndex | PineconeVectorIndex:
    """Reuse vector index so in-memory embeddings persist process-wide."""

    global _shared_vector_index
    if _shared_vector_index is None:
        _shared_vector_index = build_vector_index(get_settings())
    return _shared_vector_index


def obtain_rag_retriever() -> RagRetriever:
    """Shared retriever bound to the process-wide index."""

    global _shared_retriever
    if _shared_retriever is None:
        _shared_retriever = RagRetriever(get_settings(), vector_index=obtain_vector_index())
    return _shared_retriever


def workflow_repository(settings: Settings | None = None) -> Repository[Workflow]:
    """Instantiate workflow repository for configured backend."""

    cfg = settings or get_settings()
    if cfg.storage_backend == "sqlite":
        return SqliteRepository(get_session_factory(), "workflow", Workflow)
    return DynamoDbRepository("workflow", Workflow)


def note_repository(settings: Settings | None = None) -> Repository[Note]:
    """Instantiate note repository for configured backend."""

    cfg = settings or get_settings()
    if cfg.storage_backend == "sqlite":
        return SqliteRepository(get_session_factory(), "note", Note)
    return DynamoDbRepository("note", Note)


def get_workflow_repository() -> Repository[Workflow]:
    """Provide workflow repository for FastAPI Depends."""

    return workflow_repository()


def get_note_repository() -> Repository[Note]:
    """Provide note repository for FastAPI Depends."""

    return note_repository()


def get_workflow_service() -> WorkflowService:
    """Construct workflow orchestration service."""

    from app.services.workflow_service import WorkflowService

    return WorkflowService(get_settings(), get_telemetry_service())
