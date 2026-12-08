# FastAPI Handbook

A hands-on learning path for [FastAPI](https://fastapi.tiangolo.com/) — a modern, high-performance Python web framework for building APIs.

## Why FastAPI?

- **ASGI-native.** FastAPI is built on the ASGI standard (via Starlette), so it handles async I/O, WebSockets, and long-lived connections natively — unlike WSGI frameworks (Flask, classic Django) which are synchronous-only per request.
- **Type hints do the work.** You declare parameters and bodies with plain Python type hints; FastAPI uses them for parsing, validation (via Pydantic v2), editor autocompletion, and documentation — all from one source of truth.
- **Automatic interactive docs.** Every app serves an OpenAPI schema plus two doc UIs for free:
  - Swagger UI at **`/docs`**
  - ReDoc at **`/redoc`**

## Requirements

- Python **3.10+**
- FastAPI **0.11x+** with Pydantic **v2**

## Install

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows (use `source .venv/bin/activate` on macOS/Linux)
pip install "fastapi[standard]"
```

The `[standard]` extra pulls in `uvicorn` (the ASGI server), the `fastapi` CLI, `python-multipart` (forms/files), `httpx`, and more.

## Running the examples

Every `.py` example is a self-contained app. From the example's folder:

```bash
fastapi dev main.py          # dev server with auto-reload (FastAPI CLI)
# or, equivalently:
uvicorn main:app --reload    # module_name:variable_name
```

Then open <http://127.0.0.1:8000/docs> (Swagger UI) or <http://127.0.0.1:8000/redoc> (ReDoc) and try the endpoints interactively.

## Learning roadmap

| Module | What you'll learn |
|---|---|
| [01-getting-started](01-getting-started/) | What FastAPI is, ASGI vs WSGI, a minimal app, uvicorn, auto docs, async vs sync handlers |
| [02-path-and-query-params](02-path-and-query-params/) | Typed path/query parameters, `Path`/`Query` validation, optional params, enums |
| [03-pydantic-models](03-pydantic-models/) | Pydantic v2 `BaseModel`, `Field()`, validators, nested models, `model_dump` |
| [04-request-body-and-responses](04-request-body-and-responses/) | Request bodies, `response_model`, status codes, forms & file uploads, custom responses |
| [05-dependency-injection](05-dependency-injection/) | `Depends()`, `Annotated`, sub-dependencies, `yield` dependencies, class-based & router-level deps |
| [06-database-sqlalchemy](06-database-sqlalchemy/) | SQLAlchemy 2.0 with FastAPI, session-per-request, CRUD, schemas vs ORM models, SQLModel |
| [07-auth-jwt](07-auth-jwt/) | OAuth2 password flow, password hashing, creating/validating JWTs, `get_current_user`, protecting routes |
| [08-middleware-cors-background](08-middleware-cors-background/) | Middleware, CORS, background tasks, lifespan events, static files |
| [09-testing](09-testing/) | `TestClient`, pytest, `dependency_overrides`, testing auth, async tests with httpx |
| [10-websockets-and-deployment](10-websockets-and-deployment/) | WebSockets, production deployment (workers, nginx), pydantic-settings, Docker |
| [project](project/) | A complete **Notes API**: FastAPI + SQLAlchemy + SQLite + JWT auth, tying all modules together |

Each module folder contains `notes.md` (the tutorial chapter) and small runnable example files. Read the notes, run the examples, do the "Try it" exercise, then move on.

Suggested order: top to bottom. Modules 06 and 07 are prerequisites for the final project.
