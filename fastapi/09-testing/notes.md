# 09 — Testing

## Why this matters

FastAPI apps are unusually easy to test: no server to spin up, no mocking HTTP — `TestClient` calls your app in-process, and `dependency_overrides` swaps real dependencies (DB, auth) for test doubles. If you structured your app with DI (module 05), testing is nearly free.

```bash
pip install pytest httpx      # httpx powers TestClient; both are in fastapi[standard]
```

## `TestClient` basics

```python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello, World"}
```

- `TestClient` has the familiar requests/httpx API: `.get`, `.post(url, json=...)`, `.post(url, data=...)` (forms), `headers=`, `params=`, `files=`.
- It runs the app **without any network** — fast enough for hundreds of tests per second.
- **Sync test functions** can test **async endpoints** — TestClient manages the event loop for you. This is the recommended default.

Run with `pytest` (files named `test_*.py`, functions named `test_*` are auto-discovered).

## Overriding dependencies

The star of the show. Replace any `Depends(...)` callable app-wide:

```python
from main import app, get_db

def override_get_db():
    db = TestingSessionLocal()          # e.g. in-memory SQLite
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
```

- The key is the **original function object**, the value is the replacement (same interface).
- Perfect for: pointing at a test database, faking the current user, freezing time, disabling rate limits.
- **Clean up** with `app.dependency_overrides.clear()` (or use a pytest fixture with teardown) so overrides don't leak between test modules.

### Test database pattern

```python
engine = create_engine("sqlite://", connect_args={"check_same_thread": False},
                       poolclass=StaticPool)      # one shared in-memory DB
TestingSessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)
```

`StaticPool` makes every connection share the *same* in-memory SQLite database (otherwise each connection gets its own empty one).

## Testing auth-protected routes

Two strategies:

**1. Override `get_current_user` (fast, unit-style):**

```python
app.dependency_overrides[get_current_user] = lambda: FAKE_USER
```

No tokens involved — you're testing the endpoint logic, not the auth machinery.

**2. Go through the real flow (integration-style):**

```python
def get_token(client):
    client.post("/register", json={"username": "u", "password": "password123"})
    r = client.post("/token", data={"username": "u", "password": "password123"})
    return r.json()["access_token"]

def test_me(client):
    token = get_token(client)
    r = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
```

Do a few full-flow tests to prove auth works, then override for the rest.

## Async tests with `httpx.AsyncClient`

Needed only when the *test itself* must be async (e.g. it awaits an async DB fixture alongside the request):

```python
import pytest
from httpx import ASGITransport, AsyncClient

@pytest.mark.anyio
async def test_root():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/")
    assert response.status_code == 200
```

- `ASGITransport(app=app)` routes requests into the app in-process (modern httpx removed the old `app=` shortcut on `AsyncClient`).
- Needs an async test runner: `pip install "anyio"` + the `anyio_backend` fixture, or `pytest-asyncio` with `@pytest.mark.asyncio`.
- Caveat: `AsyncClient` does not trigger lifespan events; use `asgi_lifespan.LifespanManager` if your tests need startup code to run.

## Fixtures for structure

```python
import pytest

@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)       # fresh tables per test
    yield TestClient(app)
    Base.metadata.drop_all(bind=engine)         # clean slate
```

## ⚠️ Gotchas

- **Override key must be the exact function object** you passed to `Depends` — import it from the same module the app uses; a same-named function imported from elsewhere silently won't match.
- **Leaked overrides**: forgetting `dependency_overrides.clear()` makes later tests mysteriously use fakes.
- **In-memory SQLite without `StaticPool`** gives each connection its own empty database — your inserts "disappear".
- **`client.post(json=...)` vs `data=...`**: JSON endpoints need `json=`, OAuth2 token endpoints need `data=` (form). Mixing them up yields 422s.
- **Module-level `TestClient(app)` with lifespan**: startup runs only when the client is used as a context manager (`with TestClient(app) as c:`) — plain construction skips lifespan.

## Best practices

- One `conftest.py` with `client` and `db` fixtures; keep tests flat and readable.
- Test the contract (status codes, response shapes), not implementation details.
- Cover the unhappy paths: 404s, 401s, 422s — they're where regressions hide.

## Try it

`app_to_test.py` + `test_app.py` in this folder form a complete worked example. Run `pytest -v` here. Then add two tests of your own: (1) creating an item with a negative price returns 422; (2) `GET /items/{id}` for a deleted item returns 404.
