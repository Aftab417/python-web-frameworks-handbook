# 08 — Middleware, CORS, Background Tasks & Lifespan

## Why this matters

Not everything belongs in an endpoint. Cross-cutting concerns — timing every request, allowing a browser frontend to call your API, sending an email *after* responding, opening a connection pool at startup — have dedicated mechanisms.

## Middleware

Middleware wraps **every** request/response. The simplest form:

```python
import time
from fastapi import Request

@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)          # run the rest of the app
    response.headers["X-Process-Time"] = str(time.perf_counter() - start)
    return response
```

- Code before `call_next` sees the incoming request; code after sees the outgoing response.
- Middleware runs in **onion order**: the *last-added* middleware is the outermost layer.
- For reusable/configurable middleware, use `app.add_middleware(SomeMiddlewareClass, **options)` (Starlette-style).

Useful built-ins: `CORSMiddleware`, `GZipMiddleware`, `TrustedHostMiddleware`, `HTTPSRedirectMiddleware`.

## CORS — letting browsers call your API

Browsers block JavaScript on `http://localhost:3000` from calling your API on `http://localhost:8000` unless the API opts in via CORS headers:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://myapp.example.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

- `allow_origins` must list exact origins (scheme + host + port).
- **`allow_origins=["*"]` cannot be combined with `allow_credentials=True`** — the browser rejects that combination; list explicit origins if you send cookies/auth headers.
- CORS errors appear in the *browser console*, not in your server logs — a classic debugging trap. Tools like curl and Swagger UI ignore CORS entirely (it's a browser mechanism).

## Background tasks — respond now, work later

```python
from fastapi import BackgroundTasks

def send_welcome_email(email: str):
    ...  # slow work

@app.post("/signup")
def signup(email: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(send_welcome_email, email)
    return {"message": "Signed up! Email on its way."}   # returns immediately
```

- The task runs **after the response is sent**, in the same process.
- `add_task` accepts sync or async functions plus their arguments.
- Good for: emails, logging, cache warming. **Not** for heavy/critical jobs — the task dies with the process and there are no retries. For that, use Celery/RQ/arq.

## Lifespan events — startup & shutdown

The modern replacement for the deprecated `@app.on_event("startup"/"shutdown")` is a lifespan context manager:

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup: runs once, before the first request
    app.state.pool = await create_pool()
    yield
    # shutdown: runs once, when the server stops
    await app.state.pool.close()

app = FastAPI(lifespan=lifespan)
```

Use it for connection pools, ML model loading, warming caches. Values stashed on `app.state` are reachable in endpoints via `request.app.state`.

## Static files

```python
from fastapi.staticfiles import StaticFiles

app.mount("/static", StaticFiles(directory="static"), name="static")
```

`mount` hands *everything* under `/static/...` to the sub-application; `static/logo.png` is served at `/static/logo.png`. `StaticFiles(..., html=True)` serves `index.html` for directory URLs — handy for hosting a built SPA next to your API.

## ⚠️ Gotchas

- **Middleware ordering surprises:** last added = first to see the request. Add CORS *last* in code if you want it outermost (usually what you want, so even error responses get CORS headers).
- **`["*"]` + credentials silently fails** in the browser — see above.
- **Background tasks are best-effort.** A crash or deploy kills queued tasks; don't use them for money-critical work.
- **`@app.on_event` is deprecated** — use `lifespan=`. Old tutorials still show `on_event`.
- **Mount paths shadow routes.** A route `@app.get("/static/info")` defined after mounting `/static` will never be reached.
- Exceptions raised **inside middleware** bypass your normal exception handlers — keep middleware thin.

## Best practices

- Keep middleware minimal (timing, request IDs, security headers); prefer dependencies for logic that only some routes need.
- Restrict `allow_origins` in production to your real frontend origins.
- Do one-time expensive setup in `lifespan`, not at import time — imports should stay fast and side-effect-free.

## Try it

Combine the pieces: an app with (1) a middleware that adds an `X-Request-ID` header (use `uuid4`), (2) CORS allowing `http://localhost:5500`, and (3) a `POST /orders` endpoint that responds instantly but writes an "order processed" line to `orders.log` via a background task 3 seconds later (use `time.sleep(3)` in a sync task function). Verify the response returns before the log line appears.
