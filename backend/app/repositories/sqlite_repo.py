"""SQLite-backed repository."""

from __future__ import annotations

from typing import Any, TypeVar

from pydantic import BaseModel
from sqlalchemy import JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.repositories.base import Repository

T = TypeVar("T", bound=BaseModel)


class StoredRow(Base):
    """Generic key-value row for DynamoDB-style keys."""

    __tablename__ = "entities"

    pk: Mapped[str] = mapped_column(String(512), primary_key=True)
    kind: Mapped[str] = mapped_column(String(64), index=True)
    payload: Mapped[dict[str, Any]] = mapped_column(JSON)


class SqliteRepository(Repository[T]):
    """Pydantic-aware SQLite repository."""

    def __init__(self, session_factory, kind: str, model: type[T]) -> None:
        self._session_factory = session_factory
        self._kind = kind
        self._model = model

    def _pk(self, key: str) -> str:
        """Build partition key string."""

        return f"{self._kind}:{key}"

    async def get(self, key: str) -> T | None:
        """Fetch entity by primary key."""

        async with self._session_factory() as session:
            row = await session.get(StoredRow, self._pk(key))
            if row is None:
                return None
            return self._model.model_validate(row.payload)

    async def put(self, item: T) -> None:
        """Persist entity (upsert)."""

        raw = item.model_dump(mode="json")
        pk_val = str(raw["id"])
        async with self._session_factory() as session:
            row = await session.get(StoredRow, self._pk(pk_val))
            if row is None:
                session.add(StoredRow(pk=self._pk(pk_val), kind=self._kind, payload=raw))
            else:
                row.payload = raw
            await session.commit()

    async def query(self, **filters: Any) -> list[T]:
        """Scan rows for kind and filter by equality on payload keys."""

        from sqlalchemy import select

        async with self._session_factory() as session:
            result = await session.execute(select(StoredRow).where(StoredRow.kind == self._kind))
            rows = result.scalars().all()
        items: list[T] = []
        for row in rows:
            payload = dict(row.payload)
            ok = True
            for fk, fv in filters.items():
                if payload.get(fk) != fv:
                    ok = False
                    break
            if ok:
                items.append(self._model.model_validate(payload))

        def _sort_key(obj: T) -> str:
            dumped = obj.model_dump(mode="json")
            return str(dumped.get("updated_at") or dumped.get("created_at") or "")

        items.sort(key=_sort_key, reverse=True)
        return items

    async def delete(self, key: str) -> None:
        """Delete entity by key."""

        async with self._session_factory() as session:
            row = await session.get(StoredRow, self._pk(key))
            if row:
                await session.delete(row)
                await session.commit()
