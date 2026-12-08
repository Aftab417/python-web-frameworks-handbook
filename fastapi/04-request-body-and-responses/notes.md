# 04 — Request Bodies & Responses

## Why this matters

`GET` endpoints read from the URL; `POST`/`PUT`/`PATCH` endpoints usually carry a JSON **body**. And what your API *returns* is just as important as what it accepts — response models are your contract with clients (and your guard against leaking fields like password hashes).

## Request body = a Pydantic model parameter

```python
class ItemCreate(BaseModel):
    name: str
    price: float
    description: str | None = None

@app.post("/items")
def create_item(item: ItemCreate):
    return item
```

Any parameter annotated with a `BaseModel` subclass is read from the JSON body. Invalid JSON or failed validation → automatic 422 with details.

### Mixing path + query + body

```python
@app.put("/items/{item_id}")
def update_item(item_id: int, item: ItemCreate, notify: bool = False):
    ...
```

FastAPI figures out each source: `item_id` from the path, `notify` from the query string, `item` from the body.

### Multiple body parameters and `Body()`

Two model parameters → FastAPI expects a JSON object with one key per parameter:

```python
@app.post("/offers")
def create_offer(item: ItemCreate, seller: Seller):
    ...
# expects: {"item": {...}, "seller": {...}}
```

To embed a *scalar* in the body (instead of it becoming a query param), use `Body()`:

```python
from fastapi import Body

@app.post("/items/{item_id}/priority")
def set_priority(item_id: int, priority: Annotated[int, Body(ge=1, le=5)]):
    ...
```

## `response_model` — the output contract

```python
class UserOut(BaseModel):
    id: int
    email: str          # note: no password field!

@app.post("/users", response_model=UserOut, status_code=201)
def create_user(user: UserCreate):
    saved = fake_save(user)     # has a password attribute
    return saved                # FastAPI filters output down to UserOut
```

`response_model` does three jobs:

1. **Filters** the returned object to only the declared fields (secrets can't leak).
2. **Validates/serializes** the output (catches bugs where you return the wrong shape).
3. **Documents** the response schema in `/docs`.

Modern alternative: annotate the return type (`def create_user(...) -> UserOut:`) — same effect. Use `response_model=` when the real return type differs from the documented one.

### `response_model_exclude_unset`

For "sparse" resources, return only fields that were actually set:

```python
@app.get("/items/{item_id}", response_model=Item, response_model_exclude_unset=True)
```

Defaulted-but-never-set fields are omitted from the JSON. Related: `response_model_exclude_none=True`.

## Status codes

```python
from fastapi import status

@app.post("/items", status_code=status.HTTP_201_CREATED)
def create(...): ...

@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(...): ...
```

Errors are raised, not returned:

```python
from fastapi import HTTPException

raise HTTPException(status_code=404, detail="Item not found")
```

## Form data and file uploads

HTML forms don't send JSON — they send `application/x-www-form-urlencoded` or `multipart/form-data`. Requires `python-multipart` (included in `fastapi[standard]`).

```python
from fastapi import Form, File, UploadFile

@app.post("/login")
def login(username: Annotated[str, Form()], password: Annotated[str, Form()]):
    ...

@app.post("/upload")
async def upload(file: UploadFile):
    contents = await file.read()        # UploadFile methods are async
    return {"filename": file.filename, "size": len(contents)}
```

- `UploadFile` is preferred over `bytes = File()`: it spools large files to disk instead of loading everything into memory, and exposes `filename`, `content_type`, and a file-like object.
- Multiple files: `files: list[UploadFile]`.

## Custom responses

```python
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse, FileResponse

@app.get("/page", response_class=HTMLResponse)
def page():
    return "<h1>Hello</h1>"

@app.get("/old")
def old():
    return RedirectResponse("/page", status_code=307)

@app.get("/download")
def download():
    return FileResponse("report.pdf", filename="report.pdf")
```

Returning a `Response` object directly bypasses `response_model` serialization entirely. `ORJSONResponse` (needs `orjson`) is a faster JSON encoder for hot endpoints.

## ⚠️ Gotchas

- **You can't mix JSON body and `Form`/`File` in one endpoint** — the request has a single content type.
- **`response_model` filtering only works via the declared model.** Returning a raw `dict` with extra keys through `response_model=UserOut` filters them too — but returning a plain dict *without* any response model sends everything, secrets included.
- **204 responses must have no body.** With `status_code=204`, return `None`.
- **GET requests shouldn't have bodies.** FastAPI technically allows `Body()` on GET, but proxies and clients often drop it. Use query params.
- **`exclude_unset` needs the *model instance* to know what was set** — it works when your handler returns a Pydantic object built with only some fields, not when every field was explicitly assigned.

## Best practices

- Three-model pattern per resource: `XCreate`, `XUpdate` (all-optional), `XOut`. Never expose your DB model directly.
- Always set an explicit `status_code` for non-200 semantics (201 create, 204 delete).
- Raise `HTTPException` for errors; never return `{"error": ...}` with a 200.

## Try it

Build a tiny in-memory "products" API: `POST /products` (201, returns `ProductOut` without the internal `cost` field), `GET /products/{id}` (404 via `HTTPException` when missing), and `POST /products/{id}/image` accepting an `UploadFile` and returning its filename and size. Confirm in `/docs` that `cost` never appears in any response schema.
