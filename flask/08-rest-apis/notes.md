# 08 — Building REST APIs

## Why APIs?

So far the server returned HTML for browsers. An API returns **data** (JSON)
for *programs* — a JavaScript frontend, a mobile app, another service. Same
Flask, same routing; only the response format and conventions change.

## Returning JSON

Three ways, most-common first:

```python
from flask import jsonify

@app.get("/api/tasks")
def list_tasks():
    return jsonify([{"id": 1, "title": "Learn Flask"}])   # list or dict → JSON

@app.get("/api/ping")
def ping():
    return {"status": "ok"}          # Flask auto-jsonifies a returned dict

@app.get("/api/task")
def one():
    return {"id": 1}, 201            # (body, status) tuple sets the code
```

`jsonify` (and the dict shortcut) sets `Content-Type: application/json` for
you. You can also return `(body, status, headers)`.

## REST conventions

REST maps CRUD onto HTTP methods over *resource* URLs:

| Method | URL | Meaning | Success status |
|--------|-----|---------|----------------|
| GET | `/api/tasks` | list all | 200 |
| POST | `/api/tasks` | create one | **201 Created** |
| GET | `/api/tasks/7` | fetch one | 200 |
| PUT/PATCH | `/api/tasks/7` | update one | 200 |
| DELETE | `/api/tasks/7` | delete one | **204 No Content** |

URLs name *things* (nouns), methods say what to *do*. `/api/getTasks` and
`/api/deleteTask?id=7` are the smell to avoid.

### Status codes that matter

- `200` OK, `201` Created (return the new resource + optionally a `Location`
  header), `204` No Content (empty body, e.g. after DELETE)
- `400` Bad Request (malformed/failed validation), `401` Unauthorized,
  `403` Forbidden, `404` Not Found, `405` Method Not Allowed
- `500` your bug

## Reading a JSON request body

```python
@app.post("/api/tasks")
def create_task():
    data = request.get_json(silent=True)     # None instead of 415/400 on bad input
    if not data or "title" not in data:
        return {"error": "title is required"}, 400
    ...
    return new_task, 201
```

- `request.get_json()` **raises** a 415 error if the client didn't send
  `Content-Type: application/json`, and 400 on malformed JSON. `silent=True`
  turns both into `None` so you can answer with your own error shape.
- `request.get_json()` parses the body; `request.form` does NOT see JSON, and
  `get_json` does not see form data. Know which one your client sends.

## Consistent error handling with `errorhandler`

Without help, a 404 in an API returns Flask's HTML error page — ugly for JSON
clients. Register handlers so *every* error is JSON:

```python
@app.errorhandler(404)
def not_found(e):
    return {"error": "not found"}, 404

@app.errorhandler(405)
def method_not_allowed(e):
    return {"error": "method not allowed"}, 405

# abort() from views routes through these too:
from flask import abort
task = TASKS.get(task_id) or abort(404)
```

You can also handle exception classes (`@app.errorhandler(KeyError)`) or write
one handler for `HTTPException` that converts anything to JSON.

## Testing your API

No browser needed — use curl, HTTPie, or Python:

```bash
curl http://127.0.0.1:5000/api/tasks
curl -X POST http://127.0.0.1:5000/api/tasks -H "Content-Type: application/json" -d "{\"title\": \"write docs\"}"
curl -X DELETE http://127.0.0.1:5000/api/tasks/1 -i
```

(PowerShell note: `curl` is an alias for `Invoke-WebRequest`; use `curl.exe`
for the real thing, or `Invoke-RestMethod`.)

## ⚠️ Gotchas

- **Forgetting the Content-Type header** in the client → `get_json()` errors
  with 415. Use `silent=True` server-side and send the header client-side.
- **Returning 200 for everything.** Clients (and you, debugging at 2 a.m.)
  rely on status codes. Create → 201, delete → 204, bad input → 400.
- **`jsonify` can't serialize model objects** — convert to dicts first (a
  `to_dict()` method on the model is the usual pattern).
- **Trailing-slash redirects**: `POST /api/tasks` vs a rule `/api/tasks/` can
  produce a 308 redirect that some clients mishandle. Match exactly.
- Dict/list return values are jsonified, but a returned *string* is HTML —
  don't `return json.dumps(...)` (wrong content type); return the dict.

## Best practices

- Prefix API routes with `/api` (or use an `api` blueprint with
  `url_prefix="/api"`).
- One consistent error shape everywhere: `{"error": "message"}`.
- Validate every field of every incoming body; never trust the client.
- Version real public APIs (`/api/v1/...`) so you can evolve them.

## Try it

1. Run `api.py` and exercise every endpoint with `curl.exe` (commands in the
   file header). Check each status code with `-i`.
2. POST with a missing `title` and with broken JSON — confirm both give a JSON
   400, not an HTML error page.
3. Add a `PATCH /api/tasks/<id>` endpoint that updates only the fields present
   in the body.
4. Add `?done=true` filtering to the list endpoint using `request.args`.
