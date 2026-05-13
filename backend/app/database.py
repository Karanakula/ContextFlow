"""Async SQLAlchemy engine and session factory."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import get_settings


class Base(DeclarativeBase):
    """Declarative base for ORM models."""


_engine = None


def get_engine():
    """Lazily create async engine for SQLite."""

    global _engine
    if _engine is None:
        url = f"sqlite+aiosqlite:///{get_settings().sqlite_path}"
        _engine = create_async_engine(url, echo=False)
    return _engine
