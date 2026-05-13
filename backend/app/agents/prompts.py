"""Prompt templates shared across agents."""

from __future__ import annotations

INTENT_CLASSIFIER = """You classify user requests for CortexFlow.
Return exactly one intent label from:
- email_triage
- schedule_meeting
- summarize_notes
- unknown

User message:
{user_input}

Context JSON (may be empty):
{context}
"""
