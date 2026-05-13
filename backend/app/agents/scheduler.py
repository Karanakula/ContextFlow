"""Meeting scheduler agent."""

from __future__ import annotations

import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from app.agents import prompts
from app.config import Settings
from app.mcp.calendar_tools import find_free_slot, propose_slot_text
from app.models.meeting import MeetingEntities, MeetingProposal


@tool
def calendar_snapshot(day_hint: str) -> str:
    """Return JSON-encoded availability hints from calendar tooling."""

    slot = find_free_slot(day_hint=day_hint, duration_minutes=30)
    return json.dumps({"slots": [slot]})


async def run_scheduler_agent(settings: Settings, text: str) -> tuple[dict[str, Any], int]:
    """Extract scheduling constraints then propose a slot."""

    extract_prompt = prompts.MEETING_EXTRACT.format(text=text)
    if not settings.openai_api_key:
        entities_model = MeetingEntities(
            attendees=["Sarah"],
            duration_minutes=30,
            topic="roadmap",
            time_constraints=text[:180],
        )
        entities = entities_model.model_dump()
        slots = find_free_slot(
            day_hint="next_available",
            duration_minutes=entities["duration_minutes"],
        )
        invite = propose_slot_text(entities_model, slots)
        proposal = MeetingProposal(
            slot_label=slots["label"],
            start_iso=slots["start"],
            end_iso=slots["end"],
            invite_text=invite,
        )
        return {"entities": entities, "proposal": proposal.model_dump()}, 240

    llm = ChatOpenAI(model="gpt-4o", temperature=0.2, api_key=settings.openai_api_key)
    extractor = llm.with_structured_output(MeetingEntities)
    entities_msg = await extractor.ainvoke(
        [
            SystemMessage(content="Extract scheduling entities faithfully."),
            HumanMessage(content=extract_prompt),
        ],
    )
    entities_model = MeetingEntities.model_validate(entities_msg)
    slots = find_free_slot(
        day_hint=entities_model.time_constraints or text[:120],
        duration_minutes=entities_model.duration_minutes,
    )
    planner_llm = ChatOpenAI(
        model="gpt-4o",
        temperature=0.3,
        api_key=settings.openai_api_key,
    )
    chained_llm = planner_llm.bind_tools([calendar_snapshot])
    planner_prompt = prompts.MEETING_PLANNER.format(
        entities=json.dumps(entities_model.model_dump()),
        slots=json.dumps(slots),
    )
    ai_msg = await chained_llm.ainvoke(
        [
            SystemMessage(content="You coordinate calendars."),
            HumanMessage(content=planner_prompt),
        ],
    )
    tool_calls = getattr(ai_msg, "tool_calls", None) or []
    tool_notes = ""
    if tool_calls:
        tool_notes = json.dumps([tc["name"] for tc in tool_calls])
    invite = propose_slot_text(entities_model, slots)
    if tool_notes:
        invite += f"\n\nPlanner invoked tools: {tool_notes}"
    proposal = MeetingProposal(
        slot_label=slots["label"],
        start_iso=slots["start"],
        end_iso=slots["end"],
        invite_text=invite,
    )
    tokens = len(planner_prompt.split()) + 200
    return {"entities": entities_model.model_dump(), "proposal": proposal.model_dump()}, tokens
