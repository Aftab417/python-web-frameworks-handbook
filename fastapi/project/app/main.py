"""Notes API entrypoint.

Run from the project/ folder:
    uvicorn app.main:app --reload
Then open http://127.0.0.1:8000/docs
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import notes, users
from app.settings import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (real projects: use Alembic migrations instead).
    Base.metadata.create_all(bind=engine)
    yield


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="A JWT-authenticated notes service — the handbook capstone project.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(notes.router)


@app.get("/health", tags=["meta"])
def health():
    """Liveness probe for load balancers and orchestrators."""
    return {"status": "ok"}
