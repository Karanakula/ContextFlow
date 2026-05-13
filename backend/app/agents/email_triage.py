"""Email classification agent."""

from __future__ import annotations

import time

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.agents import prompts
from app.config import Settings
from app.models.email import EmailTriageResult
from app.utils import mocks


async def run_email_triage(
    settings: Settings,
    *,
    subject: str,
    body: str,
) -> tuple[dict[str, object], int]:
    """Return structured triage output plus heuristic token estimate."""

    prompt_text = prompts.EMAIL_TRIAGE.format(subject=subject, body=body)
    if not settings.openai_api_key:
        result = mocks.mock_email_triage(subject, body)
        estimate = max(len(prompt_text.split()), len(str(result).split()))
        return result, estimate
    llm = ChatOpenAI(model="gpt-4o", temperature=0.2, api_key=settings.openai_api_key)
    structured = llm.with_structured_output(EmailTriageResult)
    message = await structured.ainvoke(
        [
            SystemMessage(content="You are an editorial inbox assistant."),
            HumanMessage(content=prompt_text),
        ],
    )
    parsed = (
        message
        if isinstance(message, EmailTriageResult)
        else EmailTriageResult.model_validate(message)
    )
    estimate_tokens = int(time.monotonic_ns() % 500 + len(prompt_text.split()) + 120)
    return parsed.model_dump(), estimate_tokens
