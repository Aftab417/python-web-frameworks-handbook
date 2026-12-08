# Demonstrates: typed path parameters, Path() validation, the :path converter,
# enums, and why route order matters.
# Run: uvicorn path_params:app --reload  ->  http://127.0.0.1:8000/docs

from enum import Enum
from typing import Annotated

from fastapi import FastAPI, Path

app = FastAPI(title="Path Parameters")


class Category(str, Enum):
    books = "books"
    games = "games"
    music = "music"


# Fixed path BEFORE parameterized path — order matters!
@app.get("/items/latest")
def latest_item():
    return {"item": "the newest one"}


@app.get("/items/{item_id}")
def read_item(
    item_id: Annotated[int, Path(ge=1, le=1_000_000, description="The item ID")],
):
    return {"item_id": item_id}


@app.get("/categories/{category}")
def by_category(category: Category):
    return {"category": category.value, "allowed": [c.value for c in Category]}


@app.get("/files/{file_path:path}")
def read_file(file_path: str):
    # /files/docs/guide/intro.txt -> file_path == "docs/guide/intro.txt"
    return {"file_path": file_path}
