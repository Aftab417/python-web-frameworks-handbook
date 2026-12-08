# 05 — Dependency Injection

## Why this matters

Dependency injection (DI) is FastAPI's superpower and the pattern behind everything "real": database sessions, the current authenticated user, shared pagination params, permission checks. Instead of every endpoint re-implementing "open a DB session" or "decode the auth token", you declare *what you need*, and FastAPI *provides* it — once per request, with caching, docs integration, and easy test-time overriding (module 09).

## `Depends()` basics

A dependency is just a callable. Its parameters are resolved exactly like endpoint parameters (query, path, headers, ... or *other dependencies*).

```python
from typing import Annotated
from fastapi import Depends, FastAPI

app = FastAPI()

def pagination(skip: int = 0, limit: int = 100) -> dict:
    return {"skip": skip, "limit": limit}

@app.get("/items")
def list_items(page: Annotated[dict, Depends(pagination)]):
    return page
```

`GET /items?skip=10&limit=5` → FastAPI calls `pagination(skip=10, limit=5)` and passes the result in as `page`. The pagination params appear in `/docs` as if declared on the endpoint.

### The `Annotated` idiom (and reuse)

Modern style puts `Depends` inside `Annotated`, and you can alias it once:

```python
PaginationDep = Annotated[dict, Depends(pagination)]

@app.get("/items")
def list_items(page: PaginationDep): ...

@app.get("/users")
def list_users(page: PaginationDep): ...
```

This alias trick is used everywhere in real apps (`SessionDep`, `CurrentUser`, ...).

## Sub-dependencies

Dependencies can depend on other dependencies — FastAPI builds the whole tree:

```python
def get_token(x_token: Annotated[str | None, Header()] = None) -> str | None:
    return x_token

def get_user(token: Annotated[str | None, Depends(get_token)]):
    if token is None:
        raise HTTPException(401, "Not authenticated")
    return decode(token)
```

Within one request, a dependency that appears multiple times in the tree is **called once and cached**. Opt out with `Depends(dep, use_cache=False)` if you need a fresh call each time.

## Dependencies with `yield` — setup and teardown

The killer feature for resources (DB sessions, files, locks):

```python
def get_db():
    db = SessionLocal()          # setup — runs before the endpoint
    try:
        yield db                 # value injected into the endpoint
    finally:
        db.close()               # teardown — runs after the response
```

- Code before `yield` = setup; code after = teardown (runs even if the endpoint raised).
- You can even catch exceptions around the `yield` (e.g., roll back a transaction on error).
- Exit code runs **after the response is sent**, so don't do anything there that should affect the response.

## Class-based dependencies

Any callable works — including a class (calling a class constructs an instance):

```python
class Paginator:
    def __init__(self, skip: int = 0, limit: int = 100):
        self.skip = skip
        self.limit = min(limit, 100)

@app.get("/products")
def products(page: Annotated[Paginator, Depends(Paginator)]):
    return {"skip": page.skip, "limit": page.limit}
```

Shortcut: `Annotated[Paginator, Depends()]` — with an empty `Depends()`, FastAPI uses the annotation's type as the callable. Classes give you real types (better autocompletion than dicts).

An *instance* with `__call__` also works — handy for parameterized dependencies:

```python
class RoleChecker:
    def __init__(self, role: str):
        self.role = role
    def __call__(self, user: CurrentUser):
        if self.role not in user.roles:
            raise HTTPException(403, "Forbidden")

require_admin = RoleChecker("admin")

@app.delete("/anything", dependencies=[Depends(require_admin)])
def dangerous(): ...
```

## Dependencies without return values (guards)

When you only need the side effect (auth check, rate limit), attach it in the decorator's `dependencies=` list — no parameter clutter:

```python
@app.get("/admin", dependencies=[Depends(verify_admin)])
def admin_panel(): ...
```

## Router-level and app-level dependencies

Apply a dependency to a whole group of routes:

```python
router = APIRouter(
    prefix="/admin",
    dependencies=[Depends(verify_admin)],   # every route in this router
)

app = FastAPI(dependencies=[Depends(log_request)])  # every route in the app
```

## ⚠️ Gotchas

- **`Depends(pagination)`, not `Depends(pagination())`** — pass the callable, don't call it. Calling it runs it once at import time and injects a stale value (or crashes).
- **The default cache:** two parameters using the same dependency get the *same* object within a request. Usually what you want (one DB session per request) — but surprising if you expected fresh values.
- **`yield` teardown timing:** cleanup runs after the response goes out; raising an exception *after* `yield` can't change an already-sent response (FastAPI will log it / surface a 500 only if nothing was sent yet).
- **Don't put `Depends` defaults on non-endpoint helper functions you also call manually** — outside FastAPI's request cycle, `Depends(...)` objects are just sentinel values, not resolved dependencies.

## Best practices

- Create `Annotated` aliases (`SessionDep`, `CurrentUser`) in one module and import them everywhere.
- Use `yield` dependencies for anything that must be cleaned up.
- Use decorator/router `dependencies=[...]` for pure guards; use parameter injection when you need the value.
- Keep dependencies small and composable — they're the building blocks of your app's architecture.

## Try it

Write a `get_settings`-style dependency returning a dict, a `verify_api_key` guard that reads an `X-API-Key` header and raises 401 unless it equals `"secret"`, and a router whose routes are all protected by the guard via `dependencies=[...]`. Confirm in `/docs` that the header parameter shows up on every protected route.
