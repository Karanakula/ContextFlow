"""Deterministic offline stubs for OpenAI and embeddings."""

from __future__ import annotations

import hashlib
from typing import Any


def fake_embeddings(texts: list[str]) -> list[list[float]]:
    """Produce pseudo-random normalized vectors derived from text hashes."""

    out: list[list[float]] = []
    dim = 1536
    for text in texts:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        vec: list[float] = []
        for i in range(dim):
            b = digest[i % len(digest)]
            vec.append((b / 255.0) * 2 - 1.0)
        out.append(vec)
    return out


def heuristic_intent(text: str) -> str:
    """Keyword-driven intent guess without an LLM."""

    lowered = text.lower()
    if "schedule" in lowered or "meeting" in lowered or "calendar" in lowered:
        return "schedule_meeting"
    if "summarize" in lowered or "notes" in lowered or "tldr" in lowered:
        return "summarize_notes"
    if "email" in lowered or "inbox" in lowered or "reply" in lowered:
        return "email_triage"
    return "unknown"


def mock_email_triage(subject: str, body: str) -> dict[str, Any]:
    """Return canned triage output."""

    return {
        "classification": "follow_up",
        "suggested_reply": (
            f"Thanks for your message regarding '{subject}'. I will review and respond shortly."
        ),
        "confidence": 0.62,
    }


def mock_summary(note_body: str) -> dict[str, Any]:
    """Return canned summary structures."""

    preview = note_body[:160].replace("\n", " ")
    return {
        "tldr": preview + ("..." if len(note_body) > 160 else ""),
        "actions": [
            "Review key decisions captured in the note.",
            "Share highlights with stakeholders.",
            "Schedule follow-up if blocking items exist.",
        ],
    }
