# The app under test for this module: a small items API with a DB-session
# dependency and a token-guard dependency — both designed to be overridden.
# Run standalone: uvicorn app_to_test:app --reload
# Test: pytest -v (see test_app.py)

from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI(title="App Under Test")


# --- "database" dependency (overridden in tests) ------------------------------

REAL_DB: dict[int, dict] = {}


def get_db() -> dict:
    return REAL_DB


# --- auth dependency (overridden in tests) ------------------------------------


def get_current_user(x_token: Annotated[str | None, Header()] = None) -> dict:
    if x_token != "prod-secret-token":
        raise HTTPException(status_code=401, detail="Invalid X-Token")
    return {"username": "real-user"}


DBDep = Annotated[dict, Depends(get_db)]
UserDep = Annotated[dict, Depends(get_current_user)]


# --- schemas ------------------------------------------------------------------


class ItemCreate(BaseModel):
    name: str = Field(min_length=1)
    price: float = Field(gt=0)


class ItemOut(ItemCreate):
    id: int
    owner: str


# --- endpoints ----------------------------------------------------------------


@app.post("/items", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
def create_item(item: ItemCreate, db: DBDep, user: UserDep):
    item_id = max(db.keys(), default=0) + 1
    record = {"id": item_id, "owner": user["username"], **item.model_dump()}
    db[item_id] = record
    return record


@app.get("/items/{item_id}", response_model=ItemOut)
def read_item(item_id: int, db: DBDep, user: UserDep):
    if item_id not in db:
        raise HTTPException(status_code=404, detail="Item not found")
    return db[item_id]


@app.get("/health")
def health():
    return {"status": "ok"}
