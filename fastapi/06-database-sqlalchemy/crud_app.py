# Demonstrates: SQLAlchemy 2.0 (DeclarativeBase, Mapped, mapped_column, select),
# session-per-request via a yield dependency, CRUD, and from_attributes schemas.
# Requires: pip install sqlalchemy
# Run: uvicorn crud_app:app --reload  ->  http://127.0.0.1:8000/docs
# Creates todos.db (SQLite) in the current folder.

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

# --- database setup -----------------------------------------------------------

engine = create_engine(
    "sqlite:///./todos.db",
    connect_args={"check_same_thread": False},  # SQLite-only setting
)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


class Todo(Base):
    __tablename__ = "todos"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    done: Mapped[bool] = mapped_column(default=False)


Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


SessionDep = Annotated[Session, Depends(get_db)]

# --- Pydantic schemas (API contract, separate from ORM models) ----------------


class TodoCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    done: bool = False


class TodoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    done: bool


# --- endpoints ----------------------------------------------------------------

app = FastAPI(title="SQLAlchemy CRUD")


@app.post("/todos", response_model=TodoOut, status_code=status.HTTP_201_CREATED)
def create_todo(data: TodoCreate, db: SessionDep):
    todo = Todo(**data.model_dump())
    db.add(todo)
    db.commit()
    db.refresh(todo)  # load the autoincremented id
    return todo


@app.get("/todos", response_model=list[TodoOut])
def list_todos(db: SessionDep, skip: int = 0, limit: int = 50):
    return db.scalars(select(Todo).offset(skip).limit(limit)).all()


@app.get("/todos/{todo_id}", response_model=TodoOut)
def read_todo(todo_id: int, db: SessionDep):
    todo = db.get(Todo, todo_id)
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo


@app.put("/todos/{todo_id}", response_model=TodoOut)
def update_todo(todo_id: int, data: TodoCreate, db: SessionDep):
    todo = db.get(Todo, todo_id)
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    todo.title = data.title
    todo.done = data.done
    db.commit()
    db.refresh(todo)
    return todo


@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int, db: SessionDep):
    todo = db.get(Todo, todo_id)
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(todo)
    db.commit()
    return None
