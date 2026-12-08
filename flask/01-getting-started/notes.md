# 01 — Getting Started with Flask

## What is Flask, really?

Flask is a **micro web framework**: it handles the plumbing between an incoming
HTTP request and your Python code, then turns your return value into an HTTP
response. "Micro" doesn't mean "for small apps" — it means the *core* is small.
You add databases, auth, and forms through extensions when you need them.

Why start with Flask instead of a bigger framework? Because nothing is hidden.
Every route, every response, every config value is something *you* wrote. That
mental model transfers to every other web framework you'll ever touch.

## WSGI in one minute

Python web servers and web frameworks talk to each other through a standard
interface called **WSGI** (Web Server Gateway Interface, PEP 3333). The contract:

- A **server** (the dev server, gunicorn, waitress) accepts TCP connections and
  parses raw HTTP.
- It calls your **application** — a Python callable — with the request details.
- The application returns the response body, status, and headers.

A Flask `app` object *is* a WSGI application. That's why you can hand the same
`app` to the dev server today and to gunicorn or waitress in production later —
they all speak WSGI.

```text
Browser ⇄ HTTP ⇄ WSGI server (dev server / waitress / gunicorn) ⇄ WSGI ⇄ Flask app ⇄ your view functions
```

## Install

```bash
python -m venv .venv
.venv\Scripts\activate      # Windows (source .venv/bin/activate on macOS/Linux)
pip install flask
python -c "import flask; print(flask.__version__)"   # should print 3.x
```

Always use a virtual environment — it keeps this project's packages isolated
from every other project on your machine.

## The minimal app

```python
from flask import Flask

app = Flask(__name__)          # create the application object

@app.route("/")                # map URL "/" to the function below
def index():                   # a "view function"
    return "Hello, Flask!"     # the response body

if __name__ == "__main__":
    app.run(debug=True)        # start the dev server
```

Line by line:

- `Flask(__name__)` — the argument tells Flask where your app lives so it can
  find templates and static files relative to it. `__name__` is almost always
  what you want.
- `@app.route("/")` — a decorator that registers the URL rule. When a request
  for `/` arrives, Flask calls `index()`.
- The return value (a string here) becomes the HTTP response body with status
  `200 OK` and content type `text/html`.

## Running the dev server

Two equivalent ways:

```bash
# 1. Run the file (works because of the __main__ block)
python app.py

# 2. Use the flask CLI — no __main__ block needed
flask --app app run --debug
```

The dev server listens on http://127.0.0.1:5000 by default. Change it with
`app.run(port=8000)` or `flask run --port 8000`.

## Debug mode

Debug mode gives you two superpowers during development:

1. **Auto-reload** — the server restarts whenever you save a file.
2. **Interactive debugger** — unhandled exceptions show an in-browser traceback
   where you can inspect variables and even run code at each frame.

Enable it with `app.run(debug=True)` or `flask run --debug`.

## ⚠️ Gotchas

- **Never run debug mode in production.** The in-browser debugger lets anyone
  who can reach the server execute arbitrary Python. Module 10 covers the
  production setup.
- **`flask run` vs `python app.py` confusion**: `flask run` ignores the
  `app.run(...)` arguments in your `__main__` block (it never executes that
  block). If your custom port "isn't working", check which command you used.
- **Port already in use**: if you see `OSError: [WinError 10048]` (or "Address
  already in use"), another process — often a previous server you forgot to stop
  — is holding port 5000. Stop it or pick another port.
- **Naming your file `flask.py`** shadows the real package and breaks the
  import. Don't.
- The dev server is single-purpose: convenient, not fast, not hardened. It is
  fine for `127.0.0.1`, wrong for the internet.

## Best practices

- One virtual environment per project; commit a `requirements.txt`
  (`pip freeze > requirements.txt`).
- Keep the `if __name__ == "__main__":` block — it makes examples runnable with
  plain `python`, which is friendlier while learning.
- Prefer `flask --app app run --debug` once you're comfortable; it's what most
  docs and teams use.

## Try it

1. Run `app.py`, visit http://127.0.0.1:5000, and confirm you see the greeting.
2. Add a second route `/bye` that returns `"Goodbye!"`. Save the file and watch
   the reloader restart the server — no manual restart needed.
3. Deliberately raise an exception inside a view (`raise ValueError("boom")`),
   reload the page, and explore the interactive debugger.
