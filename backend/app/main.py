"""FastAPI application entry."""

from __future__ import annotations

import uuid
from contextlib import asynccontextmanager

import structlog.contextvars
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import routes_notes, routes_telemetry, routes_workflows, ws
from app.config import get_settings
from app.database import init_db
from app.logging_config import configure_logging, get_logger

LOG = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize persistence on startup."""

    configure_logging(get_settings().log_level)
    await init_db()
    yield


app = FastAPI(title="CortexFlow API", lifespan=lifespan)
settings = get_settings()
origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def correlation_middleware(request: Request, call_next):
    """Attach correlation IDs for structured logs."""

    cid = request.headers.get("x-correlation-id", str(uuid.uuid4()))
    structlog.contextvars.bind_contextvars(correlation_id=cid)
    response = await call_next(request)
    response.headers["x-correlation-id"] = cid
    return response


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    """Normalize validation failures."""

    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "validation_error",
                "message": "Request payload failed validation",
                "details": exc.errors(),
            },
        },
    )


@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException):
    """Normalize HTTP errors."""

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": "http_error",
                "message": str(exc.detail),
                "details": {},
            },
        },
    )


@app.exception_handler(Exception)
async def unhandled_error(request: Request, exc: Exception):
    """Catch-all guardrail."""

    LOG.exception("unhandled_exception")
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "internal_error",
                "message": "Unexpected server error",
                "details": {"hint": str(exc)},
            },
        },
    )


app.include_router(routes_workflows.router, prefix="/api")
app.include_router(routes_notes.router, prefix="/api")
app.include_router(routes_telemetry.router, prefix="/api")
app.include_router(ws.router)


@app.get("/healthz")
async def health() -> dict[str, str]:
    """Liveness probe."""

    return {"status": "ok"}
