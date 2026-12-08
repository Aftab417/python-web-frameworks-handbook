# Demonstrates: required/optional/defaulted query params, Query() validation
# (min_length, pattern, ge/le), list query params, and aliases.
# Run: uvicorn query_params:app --reload  ->  http://127.0.0.1:8000/docs

from typing import Annotated

from fastapi import FastAPI, Query

app = FastAPI(title="Query Parameters")


@app.get("/items")
def list_items(
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
):
    """Pagination: /items?skip=20&limit=5"""
    return {"skip": skip, "limit": limit}


@app.get("/search")
def search(
    q: Annotated[
        str | None,
        Query(min_length=3, max_length=50, description="Search text"),
    ] = None,
    tag: Annotated[str | None, Query(pattern=r"^[a-z0-9-]+$")] = None,
    required_token: Annotated[str, Query(alias="req-token")] = ...,  # required, dashed alias
):
    return {"q": q, "tag": tag, "token": required_token}


@app.get("/multi")
def multi(tags: Annotated[list[str], Query()] = []):
    """Repeated params: /multi?tags=python&tags=web -> ["python", "web"]"""
    return {"tags": tags}
