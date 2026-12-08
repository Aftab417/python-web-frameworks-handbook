# Demonstrates: async vs sync route handlers and why blocking the event loop is bad.
# Run: uvicorn async_vs_sync:app --reload
# Try opening /good-async in two tabs at once (both finish ~2s),
# then /bad-async in two tabs (the second waits for the first!).

import asyncio
import time

from fastapi import FastAPI

app = FastAPI(title="Async vs Sync")


@app.get("/good-async")
async def good_async():
    """Non-blocking sleep: the event loop stays free for other requests."""
    await asyncio.sleep(2)
    return {"style": "async def + await", "blocked_server": False}


@app.get("/good-sync")
def good_sync():
    """Blocking sleep, but in a plain `def`: FastAPI runs it in a threadpool."""
    time.sleep(2)
    return {"style": "def + threadpool", "blocked_server": False}


@app.get("/bad-async")
async def bad_async():
    """ANTI-PATTERN: blocking call inside async def freezes the whole event loop."""
    time.sleep(2)  # never do this in async def!
    return {"style": "async def + blocking call", "blocked_server": True}
