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
