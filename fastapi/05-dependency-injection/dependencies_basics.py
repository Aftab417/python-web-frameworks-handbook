# Demonstrates: Depends(), Annotated aliases, sub-dependencies, and
# per-request dependency caching.
# Run: uvicorn dependencies_basics:app --reload  ->  http://127.0.0.1:8000/docs

import itertools
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException

app = FastAPI(title="Dependency Injection — Basics")

_counter = itertools.count(1)


def pagination(skip: int = 0, limit: int = 100) -> dict:
    return {"skip": skip, "limit": min(limit, 100)}


# Reusable Annotated alias — the idiom used in real projects.
PaginationDep = Annotated[dict, Depends(pagination)]


def request_id() -> int:
    """Each call returns a new number — used below to show per-request caching."""
    return next(_counter)


def sub_dependency(rid: Annotated[int, Depends(request_id)]) -> str:
    return f"sub saw request id {rid}"


@app.get("/items")
def list_items(page: PaginationDep):
    return {"page": page, "items": ["a", "b", "c"][page["skip"] : page["skip"] + page["limit"]]}


@app.get("/cache-demo")
def cache_demo(
    rid_direct: Annotated[int, Depends(request_id)],
    via_sub: Annotated[str, Depends(sub_dependency)],
):
    # request_id appears twice in the tree but is called ONCE per request:
    # rid_direct and the id inside via_sub are always equal.
    return {"rid_direct": rid_direct, "via_sub": via_sub}


def get_token(x_token: Annotated[str | None, Header()] = None) -> str:
    if x_token != "secret":
        raise HTTPException(status_code=401, detail="Invalid or missing X-Token header")
    return x_token


@app.get("/protected", dependencies=[Depends(get_token)])
def protected():
    """Guard-style dependency: we don't need the value, only the check."""
    return {"ok": True}
