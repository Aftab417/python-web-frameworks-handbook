# Demonstrates: the minimal FastAPI app and automatic docs.
# Run: fastapi dev main.py   (or: uvicorn main:app --reload)
# Then open http://127.0.0.1:8000/docs

from fastapi import FastAPI

app = FastAPI(title="Getting Started", description="A minimal FastAPI app")


@app.get("/")
def read_root():
    """Root endpoint. The docstring shows up in /docs."""
    return {"message": "Hello, World"}


@app.get("/ping")
def ping():
    return {"pong": True}
