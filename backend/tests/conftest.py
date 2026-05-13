"""Pytest configuration."""

from __future__ import annotations

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.database import init_db
from app.main import app


@pytest_asyncio.fixture(autouse=True)
async def prepare_db():
    """Ensure SQLite schema exists."""

    await init_db()


@pytest_asyncio.fixture
async def client():
    """Async HTTP client against in-memory app."""

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture(autouse=True)
def reset_vector_singleton():
    """Isolate vector singleton between tests."""

    import app.deps as deps

    deps._shared_vector_index = None
    deps._shared_retriever = None
    yield
    deps._shared_vector_index = None
    deps._shared_retriever = None
