# Demonstrates: TestClient, pytest fixtures, dependency_overrides for both the
# DB and the auth dependency, testing protected routes, and error paths.
# Run: pytest -v   (from this folder; requires pytest + httpx)

import pytest
from fastapi.testclient import TestClient

from app_to_test import app, get_current_user, get_db

# --- test doubles -------------------------------------------------------------

FAKE_USER = {"username": "test-user"}


@pytest.fixture
def client():
    """Fresh fake DB + fake user for every test; overrides cleaned up after."""
    test_db: dict[int, dict] = {}

    app.dependency_overrides[get_db] = lambda: test_db
    app.dependency_overrides[get_current_user] = lambda: FAKE_USER

    yield TestClient(app)

    app.dependency_overrides.clear()


# --- tests --------------------------------------------------------------------


def test_health_needs_no_auth():
    # No fixture: even without overrides, /health has no dependencies.
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_item(client):
    response = client.post("/items", json={"name": "Widget", "price": 9.99})
    assert response.status_code == 201
    body = response.json()
    assert body == {"id": 1, "name": "Widget", "price": 9.99, "owner": "test-user"}


def test_create_then_read(client):
    created = client.post("/items", json={"name": "Gadget", "price": 5}).json()
    response = client.get(f"/items/{created['id']}")
    assert response.status_code == 200
    assert response.json()["name"] == "Gadget"


def test_read_missing_item_is_404(client):
    response = client.get("/items/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Item not found"


def test_invalid_body_is_422(client):
    response = client.post("/items", json={"name": "", "price": -1})
    assert response.status_code == 422


def test_real_auth_rejects_bad_token():
    # No override here: exercise the REAL get_current_user dependency.
    app.dependency_overrides.clear()
    response = TestClient(app).get("/items/1", headers={"X-Token": "wrong"})
    assert response.status_code == 401


def test_real_auth_accepts_good_token():
    app.dependency_overrides.clear()
    response = TestClient(app).get("/items/1", headers={"X-Token": "prod-secret-token"})
    # Authenticated, but the item doesn't exist in the real (empty) DB:
    assert response.status_code == 404
