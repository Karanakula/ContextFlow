"""FastAPI application entry."""

from __future__ import annotations

from fastapi import FastAPI

from app.config import get_settings
from app.logging_config import configure_logging


configure_logging(get_settings().log_level)

app = FastAPI(title="CortexFlow API")


@app.get("/healthz")
async def health() -> dict[str, str]:
    """Liveness probe."""

    return {"status": "ok"}
