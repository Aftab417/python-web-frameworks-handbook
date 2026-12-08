# Demonstrates: request body models, response_model filtering, status codes,
# HTTPException, multiple body params, and exclude_unset.
# Run: uvicorn bodies_and_responses:app --reload  ->  http://127.0.0.1:8000/docs

from typing import Annotated

from fastapi import Body, FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI(title="Bodies & Responses")


class ItemCreate(BaseModel):
    name: str
    price: float
    cost: float  # internal field — must never appear in responses
    description: str | None = None


class ItemOut(BaseModel):
    id: int
    name: str
    price: float
    description: str | None = None


class Seller(BaseModel):
    name: str
    rating: float


DB: dict[int, ItemCreate] = {}


@app.post("/items", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
def create_item(item: ItemCreate):
    item_id = len(DB) + 1
    DB[item_id] = item
    # We return an object that HAS `cost`, but response_model filters it out.
    return {"id": item_id, **item.model_dump()}


@app.get(
    "/items/{item_id}",
    response_model=ItemOut,
    response_model_exclude_unset=True,
)
def read_item(item_id: int):
    if item_id not in DB:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"id": item_id, **DB[item_id].model_dump(exclude_unset=True)}


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int):
    if item_id not in DB:
        raise HTTPException(status_code=404, detail="Item not found")
    del DB[item_id]
    return None  # 204 = no body


@app.post("/offers")
def create_offer(
    item: ItemCreate,
    seller: Seller,
    discount_percent: Annotated[int, Body(ge=0, le=90)] = 0,
):
    # Expects: {"item": {...}, "seller": {...}, "discount_percent": 10}
    final = item.price * (1 - discount_percent / 100)
    return {"seller": seller.name, "final_price": round(final, 2)}
