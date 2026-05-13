"""API smoke tests."""

from __future__ import annotations


async def test_health(client):
    """Health endpoint responds."""

    resp = await client.get("/healthz")
    assert resp.status_code == 200
