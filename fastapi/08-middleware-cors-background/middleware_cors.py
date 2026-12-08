# Demonstrates: custom @app.middleware("http") (request timing), CORSMiddleware
# configuration, and middleware ordering.
# Run: uvicorn middleware_cors:app --reload
# Check response headers: curl -i http://127.0.0.1:8000/
# See CORS preflight:     curl -i -X OPTIONS http://127.0.0.1:8000/ ^
#                           -H "Origin: http://localhost:3000" ^
#                           -H "Access-Control-Request-Method: GET"

import time
import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Middleware & CORS")


@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Process-Time"] = f"{time.perf_counter() - start:.4f}s"
    return response


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request.state.request_id = str(uuid.uuid4())
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    return response


# Added LAST -> outermost layer: even error responses get CORS headers.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root(request: Request):
    return {"request_id": request.state.request_id}
