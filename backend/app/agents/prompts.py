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

EMAIL_TRIAGE = """You triage emails and draft concise replies.

Examples:
Subject: Production outage on checkout
Body: Payments failing since 10 UTC...
Classification: urgent
Suggested reply: Acknowledged — escalating to on-call and rolling back deploy while investigating RCA.

Subject: Monthly newsletter
Body: Here's what's new this month...
Classification: newsletter
Suggested reply: Thanks — capturing internally without needing action.

Now triage:
Subject: {subject}
Body: {body}

Respond using structured JSON matching the schema.
"""

MEETING_EXTRACT = """Extract scheduling entities from the user's natural-language request.

Rules:
- attendees must be people names if explicit else infer placeholders like Team Member if ambiguous.
- duration_minutes default 30.
- topic should summarize meeting intent briefly.

User message:
{text}
"""

MEETING_PLANNER = """You convert scheduling entities plus availability windows into a polished invite.

Entities JSON:
{entities}

Availability slots JSON:
{slots}

Pick best slot and return concise reasoning plus formatted invite text.
"""

NOTE_SUMMARY = """Summarize the following note.

Requirements:
- One TL;DR paragraph under 120 words.
- Exactly three actionable bullets labeled Action 1..Action 3.

Note title: {title}
Note body:
{body}
"""

NOTE_QUERY = """Answer strictly based on retrieved snippets.

Question:
{question}

Snippets:
{snippets}

Citations format at end: [note_id:chunk_index] per snippet used."""
