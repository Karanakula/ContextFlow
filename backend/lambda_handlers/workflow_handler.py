"""AWS Lambda entry using WorkflowService."""

from __future__ import annotations

import asyncio
import json
from typing import Any

from app.config import get_settings
from app.deps import get_telemetry_service
from app.logging_config import configure_logging


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    """Run workflows synchronously for Lambda demos."""

    configure_logging(get_settings().log_level)
    from app.services.workflow_service import WorkflowService

    body_raw = event.get("body") or "{}"
    if isinstance(body_raw, str):
        payload = json.loads(body_raw)
    else:
        payload = body_raw
    text = str(payload.get("input", ""))
    ctx = payload.get("context") or {}

    async def _runner():
        service = WorkflowService(get_settings(), get_telemetry_service())
        wf = await service.run_to_completion(text, ctx)
        return wf.model_dump(mode="json") if wf else {}

    result = asyncio.run(_runner())
    return {"statusCode": 200, "body": json.dumps(result)}
