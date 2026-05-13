"""AWS DynamoDB repository implementation."""

from __future__ import annotations

import json
from typing import Any, TypeVar

import aioboto3
from botocore.exceptions import ClientError
from pydantic import BaseModel

from app.config import get_settings
from app.logging_config import get_logger
from app.repositories.base import Repository

T = TypeVar("T", bound=BaseModel)

LOG = get_logger(__name__)


class DynamoDbRepository(Repository[T]):
    """Best-effort DynamoDB adapter sharing the Repository contract."""

    def __init__(self, kind: str, model: type[T]) -> None:
        settings = get_settings()
        self._table_name = settings.dynamo_table_name
        self._kind = kind
        self._model = model
        self._session = aioboto3.Session()

    def _pk(self, key: str) -> str:
        """Return Dynamo partition key."""

        return f"{self._kind}#{key}"

    async def get(self, key: str) -> T | None:
        """Fetch entity by primary key."""

        async with self._session.resource("dynamodb", region_name="us-east-1") as dynamo:
            table = await dynamo.Table(self._table_name)
            try:
                resp = await table.get_item(Key={"pk": self._pk(key)})
            except ClientError as exc:
                LOG.warning("dynamo_get_failed", error=str(exc))
                return None
            item = resp.get("Item")
            if not item:
                return None
            raw_payload = item.get("payload")
            if isinstance(raw_payload, str):
                payload = json.loads(raw_payload)
            else:
                payload = dict(raw_payload or {})
            return self._model.model_validate(payload)

    async def put(self, item: T) -> None:
        """Persist entity (upsert)."""

        raw = item.model_dump(mode="json")
        pk_val = str(raw["id"])
        async with self._session.resource("dynamodb", region_name="us-east-1") as dynamo:
            table = await dynamo.Table(self._table_name)
            await table.put_item(
                Item={
                    "pk": self._pk(pk_val),
                    "kind": self._kind,
                    "payload": json.dumps(raw),
                },
            )

    async def query(self, **filters: Any) -> list[T]:
        """Scan the table and filter client-side for parity with SQLite."""

        async with self._session.resource("dynamodb", region_name="us-east-1") as dynamo:
            table = await dynamo.Table(self._table_name)
            scan_kwargs: dict[str, Any] = {}
            items: list[T] = []
            while True:
                resp = await table.scan(**scan_kwargs)
                for row in resp.get("Items", []):
                    if row.get("kind") != self._kind:
                        continue
                    raw_payload = row.get("payload")
                    if isinstance(raw_payload, str):
                        payload = json.loads(raw_payload)
                    else:
                        payload = dict(raw_payload or {})
                    ok = True
                    for fk, fv in filters.items():
                        if payload.get(fk) != fv:
                            ok = False
                            break
                    if ok:
                        items.append(self._model.model_validate(payload))
                token = resp.get("LastEvaluatedKey")
                if not token:
                    break
                scan_kwargs["ExclusiveStartKey"] = token

        def _sort_key(obj: T) -> str:
            dumped = obj.model_dump(mode="json")
            return str(dumped.get("updated_at") or dumped.get("created_at") or "")

        items.sort(key=_sort_key, reverse=True)
        return items

    async def delete(self, key: str) -> None:
        """Delete entity by key."""

        async with self._session.resource("dynamodb", region_name="us-east-1") as dynamo:
            table = await dynamo.Table(self._table_name)
            await table.delete_item(Key={"pk": self._pk(key)})
