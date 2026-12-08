# 02 — Path & Query Parameters

## Why this matters

Almost every endpoint takes input from the URL: an ID in the path (`/items/42`) or filters in the query string (`/items?skip=0&limit=10`). In FastAPI you declare these as **typed function parameters** and get parsing, validation, docs, and clear 422 errors for free.

## Path parameters

```python
@app.get("/items/{item_id}")
def read_item(item_id: int):
    return {"item_id": item_id}
```

- `{item_id}` in the path is matched to the function parameter of the same name.
- The `int` annotation makes FastAPI **convert and validate**: `/items/42` → `42` (an actual `int`); `/items/foo` → automatic `422 Unprocessable Entity` with a JSON error body.

How FastAPI decides where a parameter comes from:

| Parameter... | Interpreted as |
|---|---|
| appears in the path template | path parameter |
| simple type (int, str, float, bool, Enum), not in path | query parameter |
| Pydantic model | request body (module 04) |

## The `:path` converter

Path params normally can't contain `/`. To capture a whole sub-path (e.g. a file path), use the Starlette `:path` converter:

```python
@app.get("/files/{file_path:path}")
def read_file(file_path: str):
    return {"file_path": file_path}   # /files/dir/sub/name.txt -> "dir/sub/name.txt"
```

## Query parameters

Any non-path simple-typed parameter becomes a query parameter:

```python
@app.get("/items")
def list_items(skip: int = 0, limit: int = 10):
    return {"skip": skip, "limit": limit}
```

- A **default value** makes it optional; no default makes it **required** (`/items` without it → 422).
- Booleans are parsed leniently: `?flag=true`, `?flag=1`, `?flag=on`, `?flag=yes` all become `True`.

### Optional parameters

Use `X | None = None` (Python 3.10+ union syntax):

```python
@app.get("/search")
def search(q: str | None = None):
    if q:
        return {"results": f"matching {q}"}
    return {"results": "everything"}
```

## Validation with `Path` and `Query`

For constraints beyond the type, wrap metadata in `Annotated` with `Path()` or `Query()`:

```python
from typing import Annotated
from fastapi import Path, Query

@app.get("/products/{product_id}")
def get_product(
    product_id: Annotated[int, Path(ge=1, le=1_000_000, description="Product ID")],
    q: Annotated[str | None, Query(min_length=3, max_length=50)] = None,
    tag: Annotated[str | None, Query(pattern=r"^[a-z0-9-]+$")] = None,
):
    ...
```

Common constraint keywords:

- Numbers: `gt`, `ge`, `lt`, `le` (greater/less than, or-equal)
- Strings: `min_length`, `max_length`, `pattern` (a regex; in Pydantic v2 it's `pattern`, **not** the old `regex=`)
- Docs metadata: `title`, `description`, `deprecated`, `alias` (e.g. `alias="item-query"` for names that aren't valid Python identifiers)

### Repeated query params (lists)

```python
@app.get("/multi")
def multi(tags: Annotated[list[str], Query()] = []):
    return {"tags": tags}   # /multi?tags=a&tags=b -> ["a", "b"]
```

You **must** use `Query()` explicitly here — otherwise a `list` parameter would be treated as a request body.

## Enums for a fixed set of values

```python
from enum import Enum

class Category(str, Enum):        # inherit str so values serialize/compare as strings
    books = "books"
    games = "games"

@app.get("/categories/{category}")
def by_category(category: Category):
    return {"category": category.value}
```

Invalid values are rejected with a 422 listing the allowed options, and `/docs` renders a dropdown.

## ⚠️ Gotchas

- **Route order matters.** Declare `/users/me` *before* `/users/{user_id}`, or `"me"` will be captured (and fail to parse) as `user_id`.
- **`pattern=`, not `regex=`.** Pydantic v2 / current FastAPI renamed the keyword; `regex=` raises an error in recent versions.
- **`Query()` inside `Annotated`, default outside.** Preferred modern style is `Annotated[str | None, Query(...)] = None`. Putting the default inside `Query(default=...)` *and* also assigning a default is an error.
- **Mutable default `= []`** is fine here (FastAPI handles it), but a cleaner habit is `= None` and normalizing inside the function.
- **`str | None = None` marks it *optional*, not *nullable-required*.** The optionality comes from the `= None` default, not the union.

## Best practices

- Always type-annotate every parameter — untyped params default to `str` and lose validation.
- Put constraints (`ge`, `min_length`, ...) directly in `Path`/`Query` instead of hand-rolled `if` checks; the constraint also lands in the OpenAPI docs.
- Use enums whenever a param has a small fixed vocabulary.

## Try it

Build a `GET /movies/{year}` endpoint where `year` must be between 1900 and 2100, with optional query params `genre` (an Enum of 3 genres) and `limit` (int, 1–50, default 10). Verify in `/docs` that invalid input produces a 422 and the genre renders as a dropdown.
