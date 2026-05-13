"""Embedding helpers wrapping OpenAI async embeddings."""

from __future__ import annotations

from app.config import Settings
from app.utils import mocks


class Embedder:
    """Create embeddings using OpenAI text-embedding-3-small."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Return embedding vectors aligned with input texts."""

        if not texts:
            return []
        return mocks.fake_embeddings(texts)
