# Demonstrates: a complete in-memory REST API — jsonify, request.get_json,
# proper status codes, and JSON error handlers.
# Run: python api.py   then try:
#   curl.exe http://127.0.0.1:5000/api/tasks
#   curl.exe -i -X POST http://127.0.0.1:5000/api/tasks -H "Content-Type: application/json" -d "{\"title\": \"write docs\"}"
#   curl.exe http://127.0.0.1:5000/api/tasks/1
#   curl.exe -i -X PUT http://127.0.0.1:5000/api/tasks/1 -H "Content-Type: application/json" -d "{\"done\": true}"
#   curl.exe -i -X DELETE http://127.0.0.1:5000/api/tasks/1
from flask import Flask, abort, jsonify, request

app = Flask(__name__)

TASKS = {
    1: {"id": 1, "title": "Learn Flask routing", "done": True},
    2: {"id": 2, "title": "Build a REST API", "done": False},
}
next_id = 3


@app.get("/api/tasks")
def list_tasks():
    return jsonify(list(TASKS.values()))                 # 200


@app.get("/api/tasks/<int:task_id>")
def get_task(task_id):
    task = TASKS.get(task_id) or abort(404)              # routed to JSON handler
    return task                                          # dict → auto-jsonified


@app.post("/api/tasks")
def create_task():
    data = request.get_json(silent=True)                 # None on bad/missing JSON
    if not data or not isinstance(data.get("title"), str) or not data["title"].strip():
        return {"error": "'title' (non-empty string) is required"}, 400

    global next_id
    task = {"id": next_id, "title": data["title"].strip(), "done": False}
    TASKS[next_id] = task
    next_id += 1
    return task, 201                                     # Created


@app.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    task = TASKS.get(task_id) or abort(404)
    data = request.get_json(silent=True)
    if data is None:
        return {"error": "request body must be JSON"}, 400

    if "title" in data:
        if not isinstance(data["title"], str) or not data["title"].strip():
            return {"error": "'title' must be a non-empty string"}, 400
        task["title"] = data["title"].strip()
    if "done" in data:
        if not isinstance(data["done"], bool):
            return {"error": "'done' must be a boolean"}, 400
        task["done"] = data["done"]
    return task                                          # 200


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    if task_id not in TASKS:
        abort(404)
    del TASKS[task_id]
    return "", 204                                       # No Content


# --- JSON error handlers: keep API errors machine-readable -----------------
@app.errorhandler(404)
def not_found(e):
    return {"error": "not found"}, 404


@app.errorhandler(405)
def method_not_allowed(e):
    return {"error": "method not allowed"}, 405


@app.errorhandler(500)
def server_error(e):
    return {"error": "internal server error"}, 500


if __name__ == "__main__":
    app.run(debug=True)
