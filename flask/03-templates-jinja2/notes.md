# 03 — Templates with Jinja2

## Why templates?

Building HTML with f-strings gets ugly fast and is dangerously easy to get
wrong (XSS). Templates separate *presentation* (HTML files) from *logic*
(Python), and Jinja2 — Flask's built-in template engine — auto-escapes values
so user input can't inject script tags.

## `render_template`

Flask looks for templates in a `templates/` folder next to your app file:

```text
03-templates-jinja2/
├── app.py
├── templates/
│   ├── base.html
│   └── index.html
└── static/
    └── style.css
```

```python
from flask import Flask, render_template

@app.route("/")
def index():
    return render_template("index.html", name="Ada", items=["a", "b"])
```

Every keyword argument becomes a variable inside the template.

## Jinja2 syntax cheat sheet

Two delimiters do almost everything:

- `{{ expression }}` — output a value
- `{% statement %}` — control flow (if / for / block / extends)
- `{# comment #}` — never rendered

### Variables and filters

```jinja
<p>Hello, {{ name }}!</p>
<p>{{ name|upper }} has {{ items|length }} items.</p>
<p>{{ description|default("No description") }}</p>
<p>{{ price|round(2) }}</p>
```

Filters transform values with `|`. Useful ones: `upper`, `lower`, `title`,
`length`, `default`, `round`, `join`, `truncate`, `safe` (careful — see
gotchas).

### Conditionals

```jinja
{% if user %}
  <p>Welcome back, {{ user }}.</p>
{% elif guest_allowed %}
  <p>Welcome, guest.</p>
{% else %}
  <p>Please log in.</p>
{% endif %}
```

### Loops

```jinja
<ul>
{% for task in tasks %}
  <li>{{ loop.index }}. {{ task }}</li>
{% else %}
  <li>No tasks yet.</li>   {# runs only when the list is empty #}
{% endfor %}
</ul>
```

`loop.index` (1-based), `loop.index0`, `loop.first`, `loop.last` are available
inside every for-loop.

## Template inheritance — the killer feature

Define the page skeleton once in `base.html`, punch holes in it with
`{% block %}`, and have every page fill the holes:

```jinja
{# base.html #}
<!doctype html>
<html>
<head>
  <title>{% block title %}My Site{% endblock %}</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
  <nav><a href="{{ url_for('index') }}">Home</a></nav>
  <main>{% block content %}{% endblock %}</main>
</body>
</html>
```

```jinja
{# index.html #}
{% extends "base.html" %}
{% block title %}Home — My Site{% endblock %}
{% block content %}
  <h1>Hello, {{ name }}!</h1>
{% endblock %}
```

Change the nav once in `base.html` and every page updates. This is how real
Flask apps are structured — the capstone project uses exactly this pattern.

## Static files

CSS, JS, and images live in `static/` and are served at `/static/...`.
Always reference them with `url_for`:

```jinja
<link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
<img src="{{ url_for('static', filename='logo.png') }}">
```

## ⚠️ Gotchas

- **`jinja2.exceptions.TemplateNotFound`** almost always means the folder is
  misnamed (`template/` instead of `templates/`) or you're running the app from
  a different file than you think. The folder must sit next to the module that
  created `Flask(__name__)`.
- **Auto-escaping is your friend.** `{{ user_input }}` renders `<script>` as
  harmless text. The `|safe` filter disables that — only ever use it on strings
  *you* generated, never on user input, or you've built an XSS hole.
- **Templates are not Python.** No list comprehensions, limited method calls.
  If you're fighting the template, compute the value in the view and pass it in.
- **Browser caching of static files**: if your CSS edit "doesn't show up",
  hard-refresh (Ctrl+F5). The dev server sends caching headers for static files.
- `{% block %}` names must match exactly between base and child templates —
  a typo'd block silently renders as empty.

## Best practices

- One `base.html`, everything else `{% extends %}` it.
- Keep logic in views; templates should mostly display.
- Use `url_for` for every internal link and static asset.
- Name templates after their route/feature (`task_form.html`, not `page2.html`).

## Try it

1. Run `app.py` and view both pages; note the shared nav from `base.html`.
2. Add a `{% block title %}` override to `about.html`.
3. Pass a list of dicts (e.g. tasks with `title` and `done` keys) to
   `index.html` and render done tasks with a strikethrough using `{% if %}`.
4. Type `<script>alert(1)</script>` logic: pass that string as a variable and
   confirm Jinja renders it as text, not a popup.
