# 01 — Getting Started

## What is FastAPI?

FastAPI is a Python web framework for building HTTP APIs. It sits on top of two libraries:

- **Starlette** — handles the web parts: routing, requests/responses, middleware, WebSockets.
- **Pydantic** — handles the data parts: parsing, validation, serialization, JSON Schema.

FastAPI's core idea: **you describe your API with ordinary Python type hints**, and the framework derives everything else — validation, error messages, serialization, and interactive documentation — from those hints. You write less code, and the code you write can't drift out of sync with the docs, because the docs are generated *from* the code.

## ASGI vs WSGI (why it matters)

- **WSGI** (Web Server Gateway Interface) is the old standard used by Flask and classic Django. It is synchronous: one worker handles one request at a time, blocking while it waits on the database or an external API.
- **ASGI** (Asynchronous Server Gateway Interface) is its successor. An ASGI app can `await` slow I/O, letting a single worker process juggle thousands of concurrent connections. It also supports protocols WSGI can't, like **WebSockets** and server-sent events.

FastAPI is an ASGI application. It needs an ASGI server to run — the standard choice is **uvicorn**.

## Install

```bash
pip install "fastapi[standard]"
```

The `[standard]` extra includes uvicorn, the `fastapi` CLI, and other commonly-needed packages. (A bare `pip install fastapi` gives you only the framework — you'd have to install `uvicorn` separately.)

## The minimal app

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello, World"}
```

Three things happened:

1. `app = FastAPI()` creates the ASGI application object.
2. `@app.get("/")` is a **path operation decorator**: it registers the function to handle `GET /`.
3. The returned dict is automatically serialized to JSON.

Run it (the file is `main.py`, the variable is `app`):

```bash
fastapi dev main.py
# or
uvicorn main:app --reload
```

`--reload` (and `fastapi dev`) watches your files and restarts on change — development only, never in production.

## Automatic docs

With the server running, open:

- **<http://127.0.0.1:8000/docs>** — Swagger UI: interactive, lets you execute requests from the browser.
- **<http://127.0.0.1:8000/redoc>** — ReDoc: clean, read-oriented reference.
- **<http://127.0.0.1:8000/openapi.json>** — the raw OpenAPI schema both UIs are built from.

You wrote zero documentation code. As you add type hints, response models, and docstrings, the docs get richer automatically.

## `async def` vs `def` route handlers

FastAPI accepts both:

```python
@app.get("/sync")
def sync_handler():          # runs in a threadpool
    ...

@app.get("/async")
async def async_handler():   # runs on the event loop
    ...
```

- **`def` (sync)**: FastAPI runs it in an external threadpool so it doesn't block the event loop. Safe for blocking code (e.g., classic SQLAlchemy, `requests`, file I/O). The threadpool is finite (~40 threads), so massive concurrency of slow sync handlers can queue up.
- **`async def`**: runs directly on the event loop. Great for `await`-able I/O (httpx, async DB drivers, `asyncio.sleep`). **But**: if you call *blocking* code inside an `async def` handler (e.g., `time.sleep`, a sync DB query), you block the entire event loop — every request on that worker stalls.

**Rule of thumb:**

- Using only sync libraries? Use plain `def`.
- Using async libraries (`await`)? Use `async def`.
- Not doing any I/O at all? Either is fine; `async def` is marginally faster since it skips the threadpool.

## ⚠️ Gotchas

- **Never call blocking code in `async def`.** `time.sleep(5)` inside an async handler freezes the whole server for 5 seconds. Use `await asyncio.sleep(5)` or make the handler plain `def`.
- **`uvicorn main:app` — module colon variable.** `main` is the filename (without `.py`), `app` is the variable. Getting this wrong is the #1 first-day error.
- **`--reload` is for development only.** It costs performance and can behave oddly with multiple workers.
- **Decorator order matters for routing.** Routes are matched top-to-bottom; register fixed paths (`/users/me`) before parameterized ones (`/users/{user_id}`).
- Returning a Python `dict`/`list` works because FastAPI JSON-encodes it — but `datetime`, `Decimal`, etc. are handled by FastAPI's encoder, not the plain `json` module. If you serialize manually, use `fastapi.encoders.jsonable_encoder`.

## Best practices

- Start every project in a virtual environment.
- Keep `main.py` as the app entrypoint; grow into routers (module 05+) as the app grows.
- Open `/docs` early and often — it's the fastest way to manually test endpoints.

## Try it

1. Create `main.py` with the minimal app above and run it with `fastapi dev main.py`.
2. Add a second endpoint `GET /ping` that returns `{"pong": True}`.
3. Add an `async def` endpoint `GET /slow` that does `await asyncio.sleep(2)` then returns `{"done": True}`. Open two browser tabs to `/slow` at once and observe that they finish at (roughly) the same time — that's ASGI concurrency at work.
