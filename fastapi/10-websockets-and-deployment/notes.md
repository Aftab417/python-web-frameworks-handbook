# 10 — WebSockets & Deployment

## Why this matters

Two final pieces of the puzzle: **WebSockets** (real-time, two-way communication — chat, live dashboards, notifications) which only exist because FastAPI is ASGI; and **deployment** — turning `uvicorn --reload` on your laptop into something that survives production traffic.

## WebSockets

HTTP is request→response, then goodbye. A WebSocket is a persistent, bidirectional connection: either side can send at any time.

```python
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()                     # complete the handshake
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"Echo: {data}")
    except WebSocketDisconnect:
        print("client left")
```

- `@app.websocket` instead of `@app.get`; the handler **must** be `async def`.
- `accept()` first, then loop on `receive_text/receive_json` and `send_text/send_json`.
- The client closing the tab raises `WebSocketDisconnect` — always handle it.
- Path/query params and `Depends()` work in WebSocket endpoints too.
- A simple **connection manager** (list of active sockets + a broadcast method) is the standard pattern for chat-style apps — see `websocket_chat.py`.
- WebSocket routes do **not** appear in `/docs` (OpenAPI doesn't describe them). Test with a browser page or `wscat`/`websocat`.

## Settings with pydantic-settings

Configuration (secret keys, DB URLs, debug flags) belongs in the **environment**, not in code. `pydantic-settings` reads env vars into a validated model:

```bash
pip install pydantic-settings
```

```python
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    app_name: str = "Notes API"
    secret_key: str                      # required -> crash early if missing
    database_url: str = "sqlite:///./app.db"
    debug: bool = False

from functools import lru_cache

@lru_cache                               # build once, reuse everywhere
def get_settings() -> Settings:
    return Settings()
```

- Env var matching is case-insensitive: `SECRET_KEY=abc` fills `secret_key`.
- An `.env` file provides development defaults; real env vars override it.
- Expose settings as a dependency (`Depends(get_settings)`) so tests can override them (module 09!).
- **Never commit `.env`** — add it to `.gitignore`; commit an `.env.example` instead.

## Production deployment

### 1. Run uvicorn properly

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

- No `--reload` in production.
- `--workers N` forks N independent processes (rule of thumb: 1–2 × CPU cores). Workers share **nothing** — no globals, no in-memory state (that includes module 07's fake user dict and naive WebSocket managers; use Redis/DB for shared state).
- Alternative: `gunicorn -k uvicorn.workers.UvicornWorker -w 4 main:app` for gunicorn's mature process management.

### 2. Put a reverse proxy in front (nginx)

Uvicorn serves HTTP; **nginx** in front handles TLS termination, static files, buffering slow clients, and load balancing:

```nginx
server {
    listen 80;
    server_name api.example.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        # WebSocket support:
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

Run uvicorn with `--proxy-headers --forwarded-allow-ips="*"` (or your proxy's IP) so the app sees the real client IP and scheme.

### 3. Docker (brief)

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./app ./app

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
docker build -t notes-api .
docker run -p 8000:8000 --env-file .env notes-api
```

In containers, prefer **one worker per container** and scale by running more containers (the orchestrator — Compose/Kubernetes — is your process manager).

## ⚠️ Gotchas

- **`while True` without `WebSocketDisconnect` handling** spews exceptions on every disconnect.
- **In-memory state breaks with `--workers > 1`.** Two clients on different workers won't see each other's broadcasts. Real apps use Redis pub/sub.
- **`0.0.0.0` binds all interfaces** — fine inside Docker/behind nginx; don't expose a bare uvicorn port to the internet.
- **Missing nginx `Upgrade`/`Connection` headers** silently break WebSockets behind the proxy (HTTP works, WS doesn't).
- **`Settings()` at import time without `lru_cache`** re-reads the environment on every call and makes test overriding harder.
- **Secrets in the image**: never `COPY .env` into a Docker image; inject env vars at runtime.

## Best practices

- One `Settings` class, loaded via a cached `get_settings` dependency.
- Log to stdout (the platform/container collects it).
- Health-check endpoint (`GET /health`) for load balancers and orchestrators.
- Pin dependency versions in `requirements.txt` for reproducible deploys.

## Try it

Run `websocket_chat.py`, open the built-in page at `/` in two browser tabs, and chat between them. Then run `settings_demo.py` twice: once bare, once with `APP_NAME="My API" DEBUG=true` set in the environment (PowerShell: `$env:APP_NAME="My API"; $env:DEBUG="true"; uvicorn settings_demo:app`), and watch `/info` change.
