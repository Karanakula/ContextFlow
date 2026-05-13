"""Embedding helpers wrapping OpenAI async embeddings."""

from __future__ import annotations

from openai import AsyncOpenAI

from app.config import Settings
from app.utils import mocks


class Embedder:
    """Create embeddings using OpenAI text-embedding-3-small."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = (
            AsyncOpenAI(api_key=settings.openai_api_key)
            if settings.openai_api_key
            else None
        )

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Return embedding vectors aligned with input texts."""

        if not texts:
            return []
        if self._client is None:
            return mocks.fake_embeddings(texts)
        resp = await self._client.embeddings.create(
            model="text-embedding-3-small",
            input=texts,
        )
        return [list(item.embedding) for item in resp.data]

    async def embed_query(self, text: str) -> list[float]:
        """Embed a single query string."""

        vectors = await self.embed_texts([text])
        return vectors[0] if vectors else []
