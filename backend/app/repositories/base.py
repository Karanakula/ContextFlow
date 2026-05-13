"""Abstract repository compatible with DynamoDB-style access patterns."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar

T = TypeVar("T")


class Repository(ABC, Generic[T]):
    """Key-value repository with minimal query surface area."""

    @abstractmethod
    async def get(self, key: str) -> T | None:
        """Fetch entity by primary key."""

    @abstractmethod
    async def put(self, item: T) -> None:
        """Persist entity (upsert)."""

    @abstractmethod
    async def query(self, **filters: Any) -> list[T]:
        """Return entities matching optional equality filters on fields."""

    @abstractmethod
    async def delete(self, key: str) -> None:
        """Delete entity by key."""
