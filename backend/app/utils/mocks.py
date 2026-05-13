"""Deterministic offline stubs for OpenAI and embeddings."""

from __future__ import annotations

import hashlib


def fake_embeddings(texts: list[str]) -> list[list[float]]:
    """Produce pseudo-random normalized vectors from text hashes."""

    out: list[list[float]] = []
    dim = 1536
    for text in texts:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        vec = [(digest[i % len(digest)] / 255.0) * 2 - 1.0 for i in range(dim)]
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
