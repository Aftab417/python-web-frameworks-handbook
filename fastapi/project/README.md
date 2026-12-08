# Notes API — the capstone project

A complete REST service that ties the whole handbook together: **FastAPI + SQLAlchemy 2.0 + SQLite + JWT auth**. Users register and log in to get a JWT; each user owns their notes and can only see and modify their own.

## Layout

```
project/
├── README.md
├── requirements.txt
└── app/
    ├── __init__.py
    ├── main.py          # app factory: lifespan, routers, health check
    ├── settings.py      # pydantic-settings config from environment/.env
    ├── database.py      # engine, SessionLocal, Base, get_db dependency
    ├── models.py        # SQLAlchemy ORM models (User, Note)
    ├── schemas.py       # Pydantic request/response schemas
    ├── auth.py          # hashing, JWT create/decode, get_current_user
    └── routers/
        ├── __init__.py
        ├── users.py     # register, token (login), me
        └── notes.py     # CRUD for the current user's notes
```

## Which module does each feature come from?

| Feature | File(s) | Handbook module |
|---|---|---|
| App structure, routers, auto docs | `main.py`, `routers/` | 01, 05 |
| Path/query params (pagination, note id) | `routers/notes.py` | 02 |
| Pydantic schemas, validators, `ConfigDict(from_attributes=True)` | `schemas.py` | 03 |
| Request bodies, `response_model`, status codes, `exclude_unset` PATCH | `routers/notes.py` | 04 |
| `Depends()`, `Annotated` aliases, session-per-request via `yield` | `database.py`, `auth.py` | 05 |
| SQLAlchemy 2.0 models, CRUD, relationships | `models.py`, `routers/notes.py` | 06 |
| OAuth2 password flow, bcrypt hashing, JWT, `get_current_user` | `auth.py`, `routers/users.py` | 07 |
| Lifespan (create tables), CORS | `main.py` | 08 |
| Settings from environment (`SECRET_KEY`, `DATABASE_URL`) | `settings.py` | 10 |

## Setup

```bash
cd project
python -m venv .venv
.venv\Scripts\activate                # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

Optional configuration via environment variables (sensible defaults exist for development):

```powershell
$env:SECRET_KEY = "paste-output-of: openssl rand -hex 32"
$env:DATABASE_URL = "sqlite:///./notes.db"
$env:ACCESS_TOKEN_EXPIRE_MINUTES = "30"
```

## Run

```bash
uvicorn app.main:app --reload
# or: fastapi dev app/main.py
```

Open <http://127.0.0.1:8000/docs>. The SQLite file `notes.db` is created automatically on startup.

## Walkthrough with curl

Register:

```bash
curl -X POST http://127.0.0.1:8000/users/register ^
  -H "Content-Type: application/json" ^
  -d "{\"username\": \"ada\", \"password\": \"secret123\"}"
```

Log in (OAuth2 password flow — this is **form** data, not JSON):

```bash
curl -X POST http://127.0.0.1:8000/users/token ^
  -d "username=ada&password=secret123"
# -> {"access_token": "eyJ...", "token_type": "bearer"}
```

Use the token (replace `TOKEN`):

```bash
curl http://127.0.0.1:8000/users/me -H "Authorization: Bearer TOKEN"

curl -X POST http://127.0.0.1:8000/notes ^
  -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" ^
  -d "{\"title\": \"First note\", \"content\": \"Hello from the Notes API\"}"

curl "http://127.0.0.1:8000/notes?skip=0&limit=10" -H "Authorization: Bearer TOKEN"

curl http://127.0.0.1:8000/notes/1 -H "Authorization: Bearer TOKEN"

curl -X PATCH http://127.0.0.1:8000/notes/1 ^
  -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" ^
  -d "{\"title\": \"Renamed note\"}"

curl -X DELETE http://127.0.0.1:8000/notes/1 -H "Authorization: Bearer TOKEN" -i
```

(The `^` line-continuations are for Windows `cmd`; use `\` on macOS/Linux, or just put each command on one line.)

Easier: click **Authorize** in `/docs` and drive everything from the browser.

## Things to verify (and learn from)

- Register a second user; confirm they can't see or delete the first user's notes (404, not 403 — we don't reveal that the note exists).
- Call any `/notes` endpoint without a token → 401.
- PATCH with only `{"title": ...}` leaves `content` untouched (`exclude_unset` at work).
- Passwords are stored bcrypt-hashed — peek into `notes.db` with any SQLite browser.
