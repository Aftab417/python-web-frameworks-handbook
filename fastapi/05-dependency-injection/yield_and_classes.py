# Demonstrates: dependencies with yield (setup/teardown), class-based
# dependencies, __call__-based parameterized guards, and router-level dependencies.
# Run: uvicorn yield_and_classes:app --reload  ->  http://127.0.0.1:8000/docs
# Watch the server console to see setup/teardown ordering.

from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException

app = FastAPI(title="Dependency Injection — yield & classes")


class FakeSession:
    """Stands in for a DB session so this example has no dependencies."""

    def __init__(self):
        print(">> session opened")
        self.closed = False

    def query(self):
        return ["row1", "row2"]

    def close(self):
        self.closed = True
        print("<< session closed")


def get_session():
    """Setup before yield, teardown after — runs even if the endpoint raises."""
    session = FakeSession()
    try:
        yield session
    finally:
        session.close()


SessionDep = Annotated[FakeSession, Depends(get_session)]


@app.get("/rows")
def rows(db: SessionDep):
    return {"rows": db.query()}


class Paginator:
    """Class-based dependency: constructor params come from the query string."""

    def __init__(self, skip: int = 0, limit: int = 100):
        self.skip = skip
        self.limit = min(limit, 100)


@app.get("/products")
def products(page: Annotated[Paginator, Depends()]):  # empty Depends() -> use the type
    return {"skip": page.skip, "limit": page.limit}


class RoleChecker:
    """Instance with __call__: a parameterized guard."""

    def __init__(self, required_role: str):
        self.required_role = required_role

    def __call__(self, x_role: Annotated[str | None, Header()] = None):
        if x_role != self.required_role:
            raise HTTPException(status_code=403, detail=f"Requires role {self.required_role!r}")


admin_router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(RoleChecker("admin"))],  # applies to EVERY route below
)


@admin_router.get("/dashboard")
def dashboard():
    return {"secret": "admin stuff"}


@admin_router.delete("/cache")
def clear_cache():
    return {"cleared": True}


app.include_router(admin_router)
