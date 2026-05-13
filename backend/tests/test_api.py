"""API smoke tests."""

from __future__ import annotations


async def test_health(client):
    """Health endpoint responds."""

    resp = await client.get("/healthz")
    assert resp.status_code == 200


async def test_create_and_fetch_workflow(client):
    """Workflow persists."""

    import asyncio

    resp = await client.post(
        "/api/workflows",
        json={"input": "Summarize my quarterly notes", "context": {}},
    )
    assert resp.status_code == 200
    wf_id = resp.json()["workflow_id"]
    await asyncio.sleep(0.3)
    detail = await client.get(f"/api/workflows/{wf_id}")
    assert detail.status_code == 200


async def test_notes_crud(client):
    """Notes lifecycle."""

    create = await client.post(
        "/api/notes",
        json={"title": "Kickoff", "body": "## Goals\nShip CortexFlow"},
    )
    assert create.status_code == 201
    note_id = create.json()["id"]
    got = await client.get(f"/api/notes/{note_id}")
    assert got.status_code == 200
    delete = await client.delete(f"/api/notes/{note_id}")
    assert delete.status_code == 204
