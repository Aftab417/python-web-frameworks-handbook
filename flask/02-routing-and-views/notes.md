# 02 — Routing and Views

## Why routing matters

Routing is the map between URLs and Python functions. Everything else in a web
app — templates, databases, auth — hangs off this map. Get comfortable here and
the rest of Flask feels small.

## Basic routes

```python
@app.route("/")
def index():
    return "home"

@app.route("/about")
def about():
    return "about"
```

One function can serve several URLs (stack the decorators), and the function
name becomes the route's **endpoint name**, which matters for `url_for` below.

## Dynamic URLs and converters

Angle brackets capture part of the URL and pass it to your view as an argument:

```python
@app.route("/user/<username>")            # string (default) — no slashes
def profile(username): ...

@app.route("/post/<int:post_id>")         # int — 404s automatically on /post/abc
def post(post_id): ...

@app.route("/price/<float:amount>")       # float
@app.route("/docs/<path:subpath>")        # like string but accepts slashes
```

Built-in converters: `string` (default), `int`, `float`, `path`, `uuid`.
Using `int:` isn't just cosmetic — Flask rejects non-matching URLs with a 404
*before* your code runs, and your view receives a real `int`, not a string.

## HTTP methods

By default a route answers only `GET` (and `HEAD`/`OPTIONS`). Opt in to others:

```python
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        ...  # process the submitted form
    return ...  # show the form
```

Flask 3.x also has shortcut decorators: `@app.get("/x")`, `@app.post("/x")`,
`@app.put`, `@app.delete`, `@app.patch`. A `POST` to a GET-only route returns
**405 Method Not Allowed** — a very common beginner surprise.

## `url_for` — never hardcode URLs

`url_for("endpoint_name", **args)` builds a URL from the *function name*:

```python
url_for("index")                      # "/"
url_for("post", post_id=7)            # "/post/7"
url_for("profile", username="ada")    # "/user/ada"
url_for("index", page=2)              # unknown args become query string: "/?page=2"
url_for("static", filename="app.css") # static files too
```

Why it matters: if you later change `/post/<int:post_id>` to
`/articles/<int:post_id>`, every `url_for("post", ...)` in templates and code
keeps working. Hardcoded `"/post/7"` strings all break silently.

## Redirects

```python
from flask import redirect, url_for

@app.route("/old-home")
def old_home():
    return redirect(url_for("index"))          # 302 by default
```

The classic pattern: after a successful `POST`, redirect instead of returning
HTML. This "Post/Redirect/Get" pattern prevents duplicate submissions when the
user refreshes (module 04 uses it heavily).

## The request object

`request` is a *context-local* — import it once and it always refers to the
current request being handled:

```python
from flask import request

request.method        # "GET", "POST", ...
request.args          # query string params: /search?q=flask → request.args["q"]
request.form          # POST form fields (module 04)
request.headers       # HTTP headers
request.cookies       # cookies sent by the browser
request.path          # "/search"
```

### Query parameters, safely

```python
q = request.args.get("q", "")              # default instead of KeyError
page = request.args.get("page", 1, type=int)  # converts, falls back on garbage
```

Prefer `.get()` over `request.args["key"]` — the bracket form aborts with a
400 error when the key is missing, which is rarely what you want for optional
parameters.

## ⚠️ Gotchas

- **Trailing slashes**: a rule defined as `/projects/` redirects `/projects` to
  it (canonical URL). But a rule defined as `/about` (no slash) returns 404 for
  `/about/`. Pick a style and be consistent.
- **`url_for` takes the endpoint (function) name, not the URL path.**
  `url_for("/about")` is wrong; `url_for("about")` is right.
- **405 vs 404**: hitting the right URL with the wrong method gives 405. If you
  see it, add the method to `methods=[...]` — don't change the URL.
- **`request.args` values are strings.** `request.args.get("page")` returns
  `"2"`, not `2`. Use `type=int` or convert yourself.
- Two view functions can't share the same name (endpoint) — Flask raises
  `AssertionError` at startup if they do.

## Best practices

- Use converters (`<int:...>`) instead of validating IDs by hand.
- Always build internal links with `url_for` — in Python *and* in templates.
- Use the method shortcut decorators (`@app.get`, `@app.post`) for clarity.
- Redirect after every successful POST.

## Try it

1. Run `app.py` and visit `/user/yourname`, `/post/42`, and `/post/notanumber`
   (note the automatic 404).
2. Visit `/search?q=flask&page=3` and confirm both params echo back correctly;
   then drop `page` and confirm the default kicks in.
3. Add a route `/double/<int:n>` that returns `n * 2` as a string, and a route
   `/half` that redirects to `/double/21` using `url_for`.
