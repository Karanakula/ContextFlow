"""LangGraph orchestrator."""

from __future__ import annotations

import operator
from typing import Annotated, Any, Literal, TypedDict


class OrchestratorState(TypedDict):
    """Mutable LangGraph state."""

    user_input: str
    intent: Literal["email_triage", "schedule_meeting", "summarize_notes", "unknown"]
    context: dict[str, Any]
    agent_outputs: Annotated[list[dict[str, Any]], operator.add]
    final_response: str
    trace: Annotated[list[dict[str, Any]], operator.add]
    error: str | None
