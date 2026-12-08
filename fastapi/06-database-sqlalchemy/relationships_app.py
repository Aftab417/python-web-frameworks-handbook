# Demonstrates: one-to-many relationships in SQLAlchemy 2.0 (ForeignKey,
# relationship, back_populates), nested Pydantic output schemas, and eager loading.
# Requires: pip install sqlalchemy
# Run: uvicorn relationships_app:app --reload  ->  http://127.0.0.1:8000/docs
# Creates blog.db (SQLite) in the current folder.

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy import ForeignKey, String, create_engine, select
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    Session,
    mapped_column,
    relationship,
    selectinload,
    sessionmaker,
)

engine = create_engine("sqlite:///./blog.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    posts: Mapped[list["Post"]] = relationship(back_populates="author")


class Post(Base):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"))
    author: Mapped[Author] = relationship(back_populates="posts")


Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


SessionDep = Annotated[Session, Depends(get_db)]


class PostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str


class AuthorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    posts: list[PostOut]  # nested schema — serialized from the relationship


app = FastAPI(title="SQLAlchemy Relationships")


@app.post("/authors", response_model=AuthorOut, status_code=status.HTTP_201_CREATED)
def create_author(name: str, db: SessionDep):
    if db.scalar(select(Author).where(Author.name == name)):
        raise HTTPException(status_code=409, detail="Author already exists")
    author = Author(name=name)
    db.add(author)
    db.commit()
    db.refresh(author)
    return author


@app.post("/authors/{author_id}/posts", response_model=PostOut, status_code=201)
def create_post(author_id: int, title: str, db: SessionDep):
    if db.get(Author, author_id) is None:
        raise HTTPException(status_code=404, detail="Author not found")
    post = Post(title=title, author_id=author_id)
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


@app.get("/authors", response_model=list[AuthorOut])
def list_authors(db: SessionDep):
    # selectinload avoids the N+1 problem AND DetachedInstanceError:
    # posts are loaded while the session is still open.
    stmt = select(Author).options(selectinload(Author.posts))
    return db.scalars(stmt).all()
