# 09 — Testing and Error Handling

## Why test a web app?

Clicking through your app after every change doesn't scale, and it misses the
routes you forgot to click. Flask's **test client** lets you make requests to
your app in-process — no server, no browser, milliseconds per test — so a full
suite runs on every save.

## The test client

Every Flask app can hand you a fake browser:

```python
client = app.test_client()
response = client.get("/")
response.status_code            # 200
response.get_data(as_text=True) # the HTML body
response.get_json()             # parsed JSON body (APIs)

client.post("/login", data={"username": "ada", "password": "pw"})   # form POST
client.post("/api/tasks", json={"title": "x"})                      # JSON POST
client.get("/dashboard", follow_redirects=True)                     # follow 302s
```

`data=` sends a form body (`request.form`); `json=` sends a JSON body with the
right content type (`request.get_json`). This mirrors modules 04 and 08.

## pytest fixtures for Flask

This is where the **application factory** (module 07) pays off — each test
builds a fresh app with test config:

```python
# conftest.py — pytest auto-discovers fixtures here
import pytest
from app import create_app

@pytest.fixture()
def app():
    app = create_app({
        "TESTING": True,                       # better errors, no error catching
        "SQLALCHEMY_DATABASE_URI": "sqlite:///",   # in-memory DB per test
        "WTF_CSRF_ENABLED": False,             # if using Flask-WTF
    })
    yield app

@pytest.fixture()
def client(app):
    return app.test_client()
```

```python
# test_routes.py
def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Welcome" in response.get_data(as_text=True)
```

Run with `pytest` (or `pytest -v`). Fixtures compose: the `client` fixture asks
for the `app` fixture; your tests just declare `client` as a parameter.

### Testing forms and auth

```python
def test_login_logout(client):
    client.post("/register", data={"username": "ada", "password": "pw"})
    rv = client.post("/login", data={"username": "ada", "password": "pw"},
                     follow_redirects=True)
    assert "Logged in" in rv.get_data(as_text=True)

    # The test client keeps cookies between requests, like a browser:
    assert client.get("/dashboard").status_code == 200
```

For asserting *session* contents, use `with client.session_transaction() as
sess:` to read or pre-set session values.

## Custom error pages

Default 404/500 pages are bare. Handle them like routes:

```python
@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404      # keep the real status code!

@app.errorhandler(500)
def server_error(e):
    return render_template("500.html"), 500
```

Trigger errors deliberately with `abort(404)` from `flask`. Note: in **debug
mode the interactive debugger swallows 500s** — your 500 handler only shows
with debug off.

## Logging

`print()` is not logging. Every Flask app has a standard-library logger:

```python
app.logger.debug("detail useful while developing")
app.logger.info("user %s logged in", username)
app.logger.warning("slow query: %sms", ms)
app.logger.error("payment failed", exc_info=True)   # includes traceback
```

Configure it once (level, format, file output) with `logging.basicConfig` or
`dictConfig` *before* creating the app. Unhandled exceptions are logged as
errors automatically. In production, log to stdout and let the platform collect
it (module 10).

## ⚠️ Gotchas

- **Testing against your dev database.** Always inject a test config with an
  in-memory or temp-file DB; a passing suite that wiped your real data is a
  bad day.
- **`TESTING=True` matters**: it propagates exceptions to the test instead of
  returning a 500 page, so failures point at the real line.
- **Redirect assertions**: a successful login returns 302, not 200. Either
  assert `status_code == 302` or pass `follow_redirects=True` and assert on
  the final page — pick consciously.
- **Module-level `app = Flask(...)` is hard to test** — config is baked in at
  import time. This is the main argument for the factory pattern.
- Custom error handlers must return the status code explicitly —
  `return render_template("404.html")` alone sends a 200, and browsers/crawlers
  will happily cache your "not found" page as a real page.

## Best practices

- `conftest.py` with `app` and `client` fixtures; every test gets a clean app.
- Test the contract (status codes, key strings, JSON shapes), not the HTML
  byte-for-byte.
- One custom template per error you care about: 404 and 500 minimum.
- Log with lazy `%s` formatting (`logger.info("x %s", val)`), not f-strings —
  the formatting cost is skipped when the level is off.

## Try it

1. Run the demo app (`python app.py`) and visit `/missing` to see the custom
   404 page, then `/boom` (debug off — see file header) for the custom 500.
2. Run `pytest -v` in this folder and read each test against the app code.
3. Break the app on purpose (change a route path) and watch which tests fail.
4. Add a test that POSTs invalid form data and asserts the error message
   appears with status 400.
