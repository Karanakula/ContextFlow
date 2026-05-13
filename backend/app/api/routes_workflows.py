"""Workflow CRUD + execution routes."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.deps import get_workflow_repository, get_workflow_service
from app.models.workflow import Workflow
from app.repositories.base import Repository

router = APIRouter(prefix="/workflows", tags=["workflows"])


class WorkflowCreate(BaseModel):
    """Payload for creating workflows."""

    input: str = Field(min_length=1)
    context: dict[str, Any] = Field(default_factory=dict)


@router.post("")
async def create_workflow(
    body: WorkflowCreate,
    service=Depends(get_workflow_service),
) -> dict[str, Any]:
    """Enqueue LangGraph execution."""

    wf = await service.launch_workflow(body.input, body.context)
    return {"workflow_id": wf.id, "status": wf.status}


@router.get("")
async def list_workflows(
    repo: Annotated[Repository[Workflow], Depends(get_workflow_repository)],
    limit: int = 20,
) -> list[dict[str, Any]]:
    """Return recent workflows."""

    rows = await repo.query()
    slim = rows[:limit]
    return [wf.model_dump(mode="json") for wf in slim]


@router.get("/{workflow_id}")
async def get_workflow(
    workflow_id: str,
    repo: Annotated[Repository[Workflow], Depends(get_workflow_repository)],
) -> dict[str, Any]:
    """Fetch workflow trace."""

    wf = await repo.get(workflow_id)
    if wf is None:
        raise HTTPException(status_code=404, detail="workflow_not_found")
    return wf.model_dump(mode="json")
