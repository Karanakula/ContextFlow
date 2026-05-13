"""Orchestrator unit-ish tests."""

from __future__ import annotations

import pytest

from app.agents.orchestrator import build_orchestrator_graph, initial_state
from app.config import get_settings
from app.deps import note_repository, obtain_rag_retriever
from app.services.telemetry_service import TelemetryService
from app.services.ws_manager import WebSocketManager


@pytest.mark.asyncio
async def test_graph_runs_offline():
    """LangGraph completes without external keys."""

    settings = get_settings()
    telemetry = TelemetryService(WebSocketManager())
    graph = build_orchestrator_graph(
        settings=settings,
        telemetry=telemetry,
        workflow_id="wf-test",
        notes_repo=note_repository(settings),
        rag=obtain_rag_retriever(),
    )
    state = initial_state("Please summarize my notes about launch risks", {})
    final_state = await graph.ainvoke(state)
    assert final_state["intent"] in {
        "email_triage",
        "schedule_meeting",
        "summarize_notes",
        "unknown",
    }
    assert final_state["final_response"]
