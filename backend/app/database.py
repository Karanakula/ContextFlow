"""Async SQLAlchemy engine and session factory."""

from __future__ import annotations

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import get_settings


class Base(DeclarativeBase):
    """Declarative base for ORM models."""


_engine = None
_session_factory: async_sessionmaker[AsyncSession] | None = None


def get_engine():
    """Lazily create async engine for SQLite."""

    global _engine
    if _engine is None:
        settings = get_settings()
        url = f"sqlite+aiosqlite:///{settings.sqlite_path}"
        _engine = create_async_engine(url, echo=False)
    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Return async sessionmaker bound to the SQLite engine."""

    global _session_factory
    if _session_factory is None:
        _session_factory = async_sessionmaker(get_engine(), expire_on_commit=False)
    return _session_factory


async def get_session() -> AsyncIterator[AsyncSession]:
    """Yield a database session for request-scoped usage."""

    factory = get_session_factory()
    async with factory() as session:
        yield session


async def init_db() -> None:
    """Create ORM tables if they do not exist."""

    from app.repositories.sqlite_repo import StoredRow

    assert StoredRow.__tablename__ == "entities"

    async with get_engine().begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
