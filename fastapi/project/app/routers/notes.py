"""Notes CRUD — every route requires authentication; users only ever see
their own notes."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select

from app import schemas
from app.auth import CurrentUser
from app.database import SessionDep
from app.models import Note, User

router = APIRouter(prefix="/notes", tags=["notes"])


def get_owned_note(note_id: int, user: User, db) -> Note:
    """Fetch a note that belongs to `user`, or 404.

    Deliberately 404 (not 403) for other users' notes: we don't reveal
    whether a note id exists at all.
    """
    note = db.get(Note, note_id)
    if note is None or note.owner_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Note not found"
        )
    return note


@router.post("", response_model=schemas.NoteOut, status_code=status.HTTP_201_CREATED)
def create_note(data: schemas.NoteCreate, current_user: CurrentUser, db: SessionDep):
    note = Note(**data.model_dump(), owner_id=current_user.id)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.get("", response_model=list[schemas.NoteOut])
def list_notes(
    current_user: CurrentUser,
    db: SessionDep,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    q: Annotated[str | None, Query(max_length=200, description="Filter by title")] = None,
):
    stmt = select(Note).where(Note.owner_id == current_user.id)
    if q:
        stmt = stmt.where(Note.title.contains(q))
    stmt = stmt.order_by(Note.updated_at.desc()).offset(skip).limit(limit)
    return db.scalars(stmt).all()


@router.get("/{note_id}", response_model=schemas.NoteOut)
def read_note(note_id: int, current_user: CurrentUser, db: SessionDep):
    return get_owned_note(note_id, current_user, db)


@router.patch("/{note_id}", response_model=schemas.NoteOut)
def update_note(
    note_id: int,
    data: schemas.NoteUpdate,
    current_user: CurrentUser,
    db: SessionDep,
):
    note = get_owned_note(note_id, current_user, db)
    # Partial update: apply only the fields the client actually sent.
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(note, field, value)
    db.commit()
    db.refresh(note)
    return note


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id: int, current_user: CurrentUser, db: SessionDep):
    note = get_owned_note(note_id, current_user, db)
    db.delete(note)
    db.commit()
    return None
