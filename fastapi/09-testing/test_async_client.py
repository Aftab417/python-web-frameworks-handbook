# Demonstrates: async tests using httpx.AsyncClient with ASGITransport.
# Use this style only when the TEST ITSELF must be async (e.g. async fixtures);
# for everything else, plain TestClient is simpler.
# Run: pytest -v test_async_client.py   (requires: pip install anyio pytest httpx)

import pytest
from httpx import ASGITransport, AsyncClient

from app_to_test import app, get_current_user, get_db


@pytest.fixture
def anyio_backend():
    """Tell anyio's pytest plugin to run async tests on asyncio."""
    return "asyncio"


@pytest.fixture
def overrides():
    app.dependency_overrides[get_db] = lambda: {}
    app.dependency_overrides[get_current_user] = lambda: {"username": "async-user"}
    yield
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_health_async():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/health")
    assert response.status_code == 200


@pytest.mark.anyio
async def test_create_item_async(overrides):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.post("/items", json={"name": "Async Widget", "price": 1.5})
    assert response.status_code == 201
    assert response.json()["owner"] == "async-user"
