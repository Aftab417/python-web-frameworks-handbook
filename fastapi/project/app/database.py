"""Engine, session factory, declarative base, and the session-per-request
dependency (handbook modules 05 and 06)."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.settings import get_settings

engine = create_engine(
    get_settings().database_url,
    # check_same_thread is SQLite-specific; harmless key removed for other DBs.
    connect_args={"check_same_thread": False}
    if get_settings().database_url.startswith("sqlite")
    else {},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    """All ORM models inherit from this."""


def get_db():
    """One SQLAlchemy session per request; always closed afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


SessionDep = Annotated[Session, Depends(get_db)]
