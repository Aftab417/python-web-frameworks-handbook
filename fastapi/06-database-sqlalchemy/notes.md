# 06 — Databases with SQLAlchemy 2.0

## Why this matters

Real APIs persist data. The standard stack for FastAPI is **SQLAlchemy** (the de-facto Python ORM) — and everything from module 05 (dependencies with `yield`) and module 03 (Pydantic models) comes together here.

We use **SQLAlchemy 2.0 style** throughout: `DeclarativeBase`, `Mapped[...]`, `mapped_column()`, and `select()` — not the legacy `declarative_base()` / `Column()` / `db.query()` style you'll see in older tutorials.

```bash
pip install sqlalchemy
```

## Engine and sessions

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    "sqlite:///./app.db",
    connect_args={"check_same_thread": False},   # SQLite + FastAPI threadpool
)
SessionLocal = sessionmaker(bind=engine, autoflush=False)
```

- The **engine** is created once per process; it manages the connection pool.
- A **Session** is a short-lived unit of work — in web apps: **one session per request**.
- `check_same_thread=False` is needed only for SQLite, because FastAPI may run a sync endpoint and its dependency on different threadpool threads.

## Declaring models (2.0 style)

```python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, String

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    notes: Mapped[list["Note"]] = relationship(back_populates="owner")

class Note(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str]
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    owner: Mapped[User] = relationship(back_populates="notes")
```

- `Mapped[int]` declares the Python type; `mapped_column()` adds column options.
- `Mapped[str | None]` → nullable column; plain `Mapped[str]` → `NOT NULL`.
- Create tables with `Base.metadata.create_all(bind=engine)` (fine for learning; real projects use **Alembic** migrations).

## Session-per-request via a `yield` dependency

This is *the* canonical FastAPI pattern:

```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

SessionDep = Annotated[Session, Depends(get_db)]
```

Every request gets a fresh session; it is always closed, even on errors.

## CRUD with 2.0 queries

```python
from sqlalchemy import select

# Create
user = User(email="ada@example.com")
db.add(user)
db.commit()
db.refresh(user)          # load DB-generated fields (id) back onto the object

# Read
user = db.get(User, 1)                                  # by primary key
user = db.scalar(select(User).where(User.email == e))   # first match or None
users = db.scalars(select(User).offset(0).limit(10)).all()

# Update
user.email = "new@example.com"
db.commit()

# Delete
db.delete(user)
db.commit()
```

`db.scalars(...)` returns ORM objects; `db.execute(...)` returns Row tuples — for single-entity queries you almost always want `scalars`/`scalar`.

## Pydantic schemas vs ORM models — two different worlds

You need **both**, and they must stay separate:

| | SQLAlchemy model | Pydantic schema |
|---|---|---|
| Purpose | database table mapping | API input/output contract |
| Lives in | `models.py` | `schemas.py` |
| Example | `User(Base)` | `UserCreate`, `UserOut` |

To return an ORM object through a Pydantic `response_model`, enable attribute reading:

```python
class NoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)   # v1 called this orm_mode
    id: int
    text: str
```

Now `return note_orm_object` just works — FastAPI validates it via `NoteOut`.

## SQLModel, briefly

[SQLModel](https://sqlmodel.tiangolo.com/) (by FastAPI's author) merges both worlds: one class that is *both* a Pydantic model and a SQLAlchemy table (`class Note(SQLModel, table=True)`). It's pleasant for small projects; plain SQLAlchemy + Pydantic remains more common in larger codebases and is what this handbook teaches — the concepts transfer directly.

## ⚠️ Gotchas

- **Forgetting `db.commit()`** — changes silently vanish when the session closes.
- **`db.refresh(obj)` after commit** if you need DB-generated values (autoincrement id, server defaults) in the response.
- **One session per request, never a global session.** Sharing one session across requests causes cross-request state leaks and thread-safety bugs.
- **`check_same_thread=False` is SQLite-only.** Don't cargo-cult it to Postgres/MySQL.
- **DetachedInstanceError**: accessing lazy-loaded relationships *after* the session closed. Access them inside the request, or use eager loading (`selectinload`).
- **`create_all` doesn't migrate.** It only creates missing tables — it won't alter existing ones. Use Alembic for schema changes.

## Best practices

- Directory layout: `database.py` (engine/session/dependency), `models.py` (ORM), `schemas.py` (Pydantic) — exactly how the final project is organized.
- Use `from_attributes=True` output schemas; never return ORM objects without a `response_model`.
- Keep queries in the endpoint (small apps) or a `crud.py`/repository layer (bigger apps).

## Try it

Extend `crud_app.py` with a `PATCH /todos/{id}` endpoint that accepts a `TodoUpdate` schema (all fields optional) and applies only the provided fields using `model_dump(exclude_unset=True)`. Then add `GET /todos?done=true` filtering with a `select().where()` clause.
