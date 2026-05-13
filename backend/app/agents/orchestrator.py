"""LangGraph orchestrator."""

from __future__ import annotations

import operator
import time
from typing import Annotated, Any, Literal, TypedDict, cast

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph
from pydantic import BaseModel, Field

from app.agents import email_triage, prompts, scheduler
from app.agents.note_summarizer import NoteAgentDeps, run_note_summarizer
from app.config import Settings
from app.models.note import Note
from app.rag.retriever import RagRetriever
from app.repositories.base import Repository
from app.services.telemetry_service import TelemetryService
from app.utils import mocks


class OrchestratorState(TypedDict):
    """Mutable LangGraph state."""

    user_input: str
    intent: Literal["email_triage", "schedule_meeting", "summarize_notes", "unknown"]
    context: dict[str, Any]
    agent_outputs: Annotated[list[dict[str, Any]], operator.add]
    final_response: str
    trace: Annotated[list[dict[str, Any]], operator.add]
    error: str | None


class IntentDecision(BaseModel):
    """Structured intent classification."""

    intent: Literal["email_triage", "schedule_meeting", "summarize_notes", "unknown"] = Field(
        description="Highest confidence routing label",
    )


def build_orchestrator_graph(
    *,
    settings: Settings,
    telemetry: TelemetryService,
    workflow_id: str,
    notes_repo: Repository[Note],
    rag: RagRetriever,
) -> Any:
    """Compile LangGraph workflow with telemetry instrumentation."""

    deps = NoteAgentDeps(settings=settings, notes=notes_repo, rag=rag)

    def wrap(node: str, runner):
        """Emit telemetry around node execution."""

        async def inner(state: OrchestratorState) -> dict[str, Any]:
            await telemetry.emit_node_entered(workflow_id, node)
            started = time.perf_counter()
            token_hint: int | None = None
            try:
                payload = await runner(state)
                if isinstance(payload, tuple):
                    updates = dict(payload[0])
                    token_hint = payload[1]
                else:
                    updates = dict(payload)
                    token_hint = updates.pop("_token_estimate", None)
                duration_ms = (time.perf_counter() - started) * 1000
                await telemetry.emit_node_completed(
                    workflow_id,
                    node,
                    duration_ms,
                    token_hint,
                )
                trace_entry = {
                    "node": node,
                    "duration_ms": duration_ms,
                    "timestamp": time.time(),
                    "tokens": token_hint,
                }
                merged = dict(updates)
                trace_entry_list = [trace_entry]
                return {**merged, "trace": trace_entry_list}
            except Exception as exc:
                duration_ms = (time.perf_counter() - started) * 1000
                await telemetry.emit_node_completed(workflow_id, node, duration_ms, None)
                await telemetry.emit_workflow_error(workflow_id, node, str(exc))
                trace_entry = {
                    "node": node,
                    "error": str(exc),
                    "duration_ms": duration_ms,
                    "timestamp": time.time(),
                }
                return {"error": str(exc), "trace": [trace_entry]}

        return inner

    async def classify_intent(state: OrchestratorState) -> dict[str, Any]:
        """Infer routing intent."""

        if not settings.openai_api_key:
            intent = mocks.heuristic_intent(state["user_input"])
            return {
                "intent": cast(
                    Literal["email_triage", "schedule_meeting", "summarize_notes", "unknown"],
                    intent,
                ),
                "_token_estimate": 24,
            }

        llm = ChatOpenAI(model="gpt-4o", temperature=0.0, api_key=settings.openai_api_key)
        structured = llm.with_structured_output(IntentDecision)
        prompt = prompts.INTENT_CLASSIFIER.format(
            user_input=state["user_input"],
            context=str(state["context"]),
        )
        decision = await structured.ainvoke(
            [
                SystemMessage(content="You route workflows with high precision."),
                HumanMessage(content=prompt),
            ],
        )
        if isinstance(decision, IntentDecision):
            model = decision
        else:
            model = IntentDecision.model_validate(decision)
        tokens = len(prompt.split()) + 32
        return {"intent": model.intent, "_token_estimate": tokens}

    async def run_email(state: OrchestratorState) -> dict[str, Any]:
        """Execute email triage."""

        ctx = state["context"]
        subject = str(ctx.get("email_subject", "General"))
        body = str(ctx.get("email_body", state["user_input"]))
        payload, est = await email_triage.run_email_triage(settings, subject=subject, body=body)
        return {
            "agent_outputs": [{"agent": "email_triage", "result": payload}],
            "_token_estimate": est,
        }

    async def run_schedule(state: OrchestratorState) -> dict[str, Any]:
        """Execute scheduler."""

        payload, est = await scheduler.run_scheduler_agent(settings, state["user_input"])
        return {
            "agent_outputs": [{"agent": "scheduler", "result": payload}],
            "_token_estimate": est,
        }

    async def run_notes(state: OrchestratorState) -> dict[str, Any]:
        """Summarize or query notes."""

        payload, est = await run_note_summarizer(deps, state["user_input"], state["context"])
        return {
            "agent_outputs": [{"agent": "note_summarizer", "result": payload}],
            "_token_estimate": est,
        }

    async def format_response(state: OrchestratorState) -> dict[str, Any]:
        """Flatten outputs into user-visible text."""

        if state.get("error"):
            text = f"Workflow failed: {state['error']}"
        elif not state["agent_outputs"]:
            text = "No specialized agent ran; intent was classified as unknown."
        else:
            parts = []
            for output in state["agent_outputs"]:
                parts.append(f"{output['agent']}: {output['result']}")
            text = "\n\n".join(parts)
        return {"final_response": text}

    def route_from_intent(state: OrchestratorState) -> str:
        """Conditional router."""

        mapping = {
            "email_triage": "email_triage",
            "schedule_meeting": "scheduler",
            "summarize_notes": "note_summarizer",
            "unknown": "format_response",
        }
        return mapping.get(state["intent"], "format_response")

    graph = StateGraph(OrchestratorState)
    graph.add_node("classify_intent", wrap("classify_intent", classify_intent))
    graph.add_node("email_triage", wrap("email_triage", run_email))
    graph.add_node("scheduler", wrap("scheduler", run_schedule))
    graph.add_node("note_summarizer", wrap("note_summarizer", run_notes))
    graph.add_node("format_response", wrap("format_response", format_response))

    graph.set_entry_point("classify_intent")
    graph.add_conditional_edges(
        "classify_intent",
        route_from_intent,
        {
            "email_triage": "email_triage",
            "scheduler": "scheduler",
            "note_summarizer": "note_summarizer",
            "format_response": "format_response",
        },
    )
    graph.add_edge("email_triage", "format_response")
    graph.add_edge("scheduler", "format_response")
    graph.add_edge("note_summarizer", "format_response")
    graph.add_edge("format_response", END)
    return graph.compile()


def initial_state(user_input: str, context: dict[str, Any] | None = None) -> OrchestratorState:
    """Seed orchestrator state."""

    return cast(
        OrchestratorState,
        {
            "user_input": user_input,
            "intent": "unknown",
            "context": context or {},
            "agent_outputs": [],
            "final_response": "",
            "trace": [{"node": "bootstrap", "timestamp": time.time()}],
            "error": None,
        },
    )
