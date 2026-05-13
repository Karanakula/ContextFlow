"""Text chunking for embeddings."""

from __future__ import annotations

import re

_CHUNK_CHARS = 2000


def chunk_note(note_body: str) -> list[str]:
    """Split note body on Markdown headings with sliding windows (~500 tokens)."""

    heading_splits = re.split(r"(?m)^(?=#+)\s*", note_body)
    chunks: list[str] = []
    for segment in heading_splits:
        segment = segment.strip()
        if not segment:
            continue
        start = 0
        while start < len(segment):
            piece = segment[start : start + _CHUNK_CHARS]
            chunks.append(piece.strip())
            start += _CHUNK_CHARS
    if not chunks and note_body.strip():
        return _window(note_body.strip())
    return [c for c in chunks if c]


def _window(text: str) -> list[str]:
    """Fallback sliding windows."""

    return [
        text[i : i + _CHUNK_CHARS].strip()
        for i in range(0, len(text), _CHUNK_CHARS // 2)
        if text[i : i + _CHUNK_CHARS].strip()
    ]
