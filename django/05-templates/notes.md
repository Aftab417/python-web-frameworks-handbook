# 05 — Templates

## What it is

Django's template language (DTL) turns HTML files with placeholders into rendered pages. A view passes a **context** dict; the template reads variables from it, loops, branches, and — crucially — **inherits** from base layouts so you write shared page chrome once.

## Why it matters

Templates are deliberately *not* full Python. They can display and lightly transform data, but business logic stays in views and models. This constraint is a feature: designers can edit templates safely, and logic can't hide in HTML.

## Where templates live

Two conventions, both configured in `settings.py`:

```python
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],   # project-level templates dir
    "APP_DIRS": True,                   # also look in each app's templates/ folder
    ...
}]
```

Recommended layout:

```
templates/                  # project-level: base.html, registration/, error pages
    base.html
blog/templates/blog/        # app-level, NAMESPACED with the app name
    post_list.html
    post_detail.html
```

⚠️ The double `blog/templates/blog/` looks silly but is essential: `APP_DIRS` merges every app's `templates/` folder into one search space. Without the inner `blog/` namespace, two apps both having `list.html` would collide silently — first app in `INSTALLED_APPS` wins. Always reference templates as `"blog/post_list.html"`.

## Variables and the context

```python
# view
return render(request, "blog/post_detail.html", {"post": post, "user_count": 3})
```

```django
{# template #}
<h1>{{ post.title }}</h1>
<p>By {{ post.author.username }} — {{ user_count }} readers</p>
```

The dot is magic: `{{ post.author }}` tries dict lookup, then attribute, then index, then a zero-argument method call. So `{{ post.get_absolute_url }}` works — **no parentheses, ever**. You cannot pass arguments to methods in templates; if you need to, that logic belongs in the view or model.

Missing variables render as empty string, not an error. Handy, but it means typos fail silently — one more reason to keep templates simple.

## Tags and filters

**Tags** (`{% %}`) do logic; **filters** (`|`) transform values.

```django
{% if user.is_authenticated %}
  Hello, {{ user.username }}!
{% else %}
  <a href="{% url 'login' %}">Log in</a>
{% endif %}

{% for post in posts %}
  <li>{{ post.title }} — {{ post.created_at|date:"Y-m-d" }}</li>
{% empty %}
  <li>No posts yet.</li>
{% endfor %}
```

Filters you'll use constantly:

| Filter | Effect |
|---|---|
| `{{ text\|truncatewords:30 }}` | first 30 words + "…" |
| `{{ dt\|date:"M j, Y" }}` | format a datetime |
| `{{ body\|linebreaks }}` | newlines → `<p>`/`<br>` |
| `{{ value\|default:"—" }}` | fallback for falsy values |
| `{{ items\|length }}` | `len()` |
| `{{ name\|title }}`, `\|upper`, `\|lower` | case transforms |
| `{{ n\|pluralize }}` | "1 comment", "2 comments" |

Other core tags: `{% url %}` (module 04), `{% csrf_token %}` (module 06), `{% comment %}`, `{% now %}`, `{% include "partial.html" %}` for reusable fragments.

**Auto-escaping** is on by default: `{{ user_input }}` renders `<script>` as text, not markup — your XSS protection. Only bypass it (`|safe`) for HTML you generated and trust.

## Template inheritance — the killer feature

Define the skeleton once:

```django
{# templates/base.html #}
<!DOCTYPE html>
<html>
<head>
  <title>{% block title %}My Site{% endblock %}</title>
</head>
<body>
  <nav>…shared nav…</nav>
  <main>
    {% block content %}{% endblock %}
  </main>
</body>
</html>
```

Child templates fill in the blocks:

```django
{# blog/templates/blog/post_list.html #}
{% extends "base.html" %}

{% block title %}Posts — {{ block.super }}{% endblock %}

{% block content %}
  {% for post in posts %} … {% endfor %}
{% endblock %}
```

`{{ block.super }}` includes the parent block's content. Typical depth: `base.html` → maybe a section base → page templates. Deeper than three levels usually hurts more than it helps.

⚠️ `{% extends %}` must be the **first** template tag in the file, and any content outside a `{% block %}` in a child template is silently ignored — a classic "why isn't my HTML showing up" bug.

## Static files

CSS/JS/images are served separately from templates:

```python
# settings.py
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]   # project-level static folder (dev)
```

```django
{% load static %}
<link rel="stylesheet" href="{% static 'css/style.css' %}">
```

⚠️ `{% load static %}` must appear in **every** template that uses `{% static %}` — it is not inherited from the base template. In development, `runserver` serves static files automatically while `DEBUG=True`; in production you run `collectstatic` and serve them via WhiteNoise or a web server (module 10).

## ⚠️ Gotchas

- Method calls take no arguments and no parentheses; `{{ post.delete }}` would actually *call* `delete()` on render — never expose destructive zero-arg methods to templates.
- Template names are looked up across *all* apps: forgetting the `app/templates/app/` namespace causes wrong-template-wins bugs that are miserable to trace.
- `{% if x %}` uses truthiness — an empty QuerySet is falsy, but testing it evaluates the query.
- DTL is not Jinja2. Similar syntax, different features (no arbitrary expressions, different filter set). Tutorials sometimes mix them up.

## Best practices

- One `base.html`; every page `{% extends %}` it.
- Push logic down: compute in the view, display in the template. If you're fighting the template language, that's the signal.
- Use `{% include %}` for repeated fragments (a post "card", pagination controls) and pass explicit context: `{% include "blog/_card.html" with post=post %}`.
- Name partials with a leading underscore (`_card.html`) by convention.

See `templates_example.md` in this folder for a complete base + child + include set.

## Try it

1. Create `templates/base.html` with `title` and `content` blocks and a nav that uses `{% url %}`.
2. Make `post_list.html` and `post_detail.html` extend it; list posts with `{% for %}`/`{% empty %}` and format dates with the `date` filter.
3. Add a `static/css/style.css`, load it in `base.html` with `{% static %}`, and confirm it applies.
4. Extract the post preview into `_card.html` and `{% include %}` it — then reuse it on a second page to feel the payoff.
