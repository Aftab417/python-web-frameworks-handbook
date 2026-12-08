# Demonstrates: BackgroundTasks (respond now, work later), the lifespan context
# manager (startup/shutdown), app.state, and mounting static files.
# Run: uvicorn background_lifespan_static:app --reload
#   POST /notify?email=a@b.c  -> instant response; watch the console 3s later.
#   GET  /static/hello.txt    -> served from the ./static folder (created at startup).

import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, Request
from fastapi.staticfiles import StaticFiles

STATIC_DIR = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- startup: runs once before the first request ---
    STATIC_DIR.mkdir(exist_ok=True)
    (STATIC_DIR / "hello.txt").write_text("Hello from a static file!\n")
    app.state.started_at = time.time()
    print(">> startup complete")
    yield
    # --- shutdown: runs once when the server stops ---
    print("<< shutting down, uptime was", round(time.time() - app.state.started_at, 1), "s")


app = FastAPI(title="Background Tasks & Lifespan", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def send_fake_email(email: str) -> None:
    """Sync task function — slow on purpose. Runs AFTER the response is sent."""
    time.sleep(3)
    print(f">> (background) email sent to {email}")


@app.post("/notify")
def notify(email: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(send_fake_email, email)
    return {"message": f"Notification queued for {email}"}  # returns immediately


@app.get("/uptime")
def uptime(request: Request):
    return {"uptime_seconds": round(time.time() - request.app.state.started_at, 1)}
