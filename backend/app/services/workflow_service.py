"""Workflow execution orchestration."""

from __future__ import annotations

import asyncio
import time
import uuid
from datetime import UTC, datetime

from app.agents.orchestrator import build_orchestrator_graph, initial_state
from app.config import Settings
from app.deps import note_repository, obtain_rag_retriever, workflow_repository
from app.logging_config import get_logger
from app.models.workflow import Workflow
from app.services.telemetry_service import TelemetryService

LOG = get_logger(__name__)


class WorkflowService:
    """Coordinates persistence, LangGraph execution, and telemetry."""

    def __init__(self, settings: Settings, telemetry: TelemetryService) -> None:
        self._settings = settings
        self._telemetry = telemetry

    async def launch_workflow(
        self,
        text: str,
        context: dict[str, object] | None = None,
    ) -> Workflow:
        """Persist workflow record then execute asynchronously."""

        wf_id = str(uuid.uuid4())
        wf = Workflow(id=wf_id, status="running", input_text=text, trace=[], intent=None)
        repo = workflow_repository(self._settings)
        await repo.put(wf)
        asyncio.create_task(self._execute(wf_id, text, context or {}))
        wf.status = "running"
        return wf

    async def run_to_completion(
        self,
        text: str,
        context: dict[str, object] | None = None,
    ) -> Workflow | None:
        """Persist workflow, execute LangGraph inline, return terminal snapshot."""

        wf_id = str(uuid.uuid4())
        wf = Workflow(id=wf_id, status="running", input_text=text, trace=[], intent=None)
        repo = workflow_repository(self._settings)
        await repo.put(wf)
        await self._execute(wf_id, text, context or {})
        return await repo.get(wf_id)

    async def _execute(self, workflow_id: str, text: str, context: dict[str, object]) -> None:
        """Run LangGraph and persist outcomes."""

        repo = workflow_repository(self._settings)
        wf = await repo.get(workflow_id)
        if wf is None:
            LOG.error("workflow_missing", workflow_id=workflow_id)
            return
        rag = obtain_rag_retriever()
        notes_repo = note_repository(self._settings)
        graph = build_orchestrator_graph(
            settings=self._settings,
            telemetry=self._telemetry,
            workflow_id=workflow_id,
            notes_repo=notes_repo,
            rag=rag,
        )
        started = time.perf_counter()
        ok = True
        await self._telemetry.emit_workflow_started(workflow_id, wf.intent)
        try:
            seed = initial_state(text, context)
            final_state = await graph.ainvoke(seed)
            wf.trace = final_state.get("trace", [])
            wf.intent = final_state.get("intent")
            wf.result = {
                "final_response": final_state.get("final_response"),
                "agent_outputs": final_state.get("agent_outputs"),
                "intent": final_state.get("intent"),
            }
            wf.status = "completed"
            await self._telemetry.emit_workflow_completed(
                workflow_id,
                wf.result,
                (time.perf_counter() - started) * 1000,
            )
        except Exception as exc:
            ok = False
            wf.status = "failed"
            wf.error = str(exc)
            await self._telemetry.emit_workflow_error(workflow_id, None, str(exc))
            LOG.exception("workflow_failed", workflow_id=workflow_id)
        duration_ms = (time.perf_counter() - started) * 1000
        await self._telemetry.record_request(duration_ms, ok)
        wf.updated_at = datetime.now(UTC)
        await repo.put(wf)
