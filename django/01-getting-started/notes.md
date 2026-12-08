# 01 — Getting Started

## What Django is (and isn't)

Django is a full-stack, server-side web framework. You describe your data as Python classes, write functions (or classes) that handle HTTP requests, and render HTML with a template engine. Django handles the plumbing: routing, database access, sessions, security headers, form parsing, and an admin UI for free.

Django is **not** a frontend framework. It renders HTML on the server. You can absolutely pair it with React/Vue (usually via Django REST Framework, module 09), but classic Django is server-rendered pages — and for most CRUD apps that's the fastest way to ship.

## Why it matters

Learning Django teaches you the anatomy of *every* web framework: request/response cycle, ORM, templating, middleware, auth. Frameworks in other languages (Rails, Laravel, Spring) follow the same shapes. Django just happens to have unusually good docs and unusually strong defaults.

## MTV architecture

A request flows like this:

```
Browser ──HTTP──▶ URLconf (urls.py) ──▶ View (views.py) ──▶ Response
                                          │        ▲
                                          ▼        │
                                       Model    Template
                                     (models.py) (.html)
```

1. **URLconf** matches the URL path to a view.
2. The **view** runs your logic: query models, process forms.
3. The view renders a **template** with a context dict and returns an `HttpResponse`.

Remember: Django's *view* = MVC's *controller*; Django's *template* = MVC's *view*.

## Project vs app — the distinction that trips everyone up

- A **project** is the whole website: settings, root URLconf, WSGI/ASGI entry points. One per site.
- An **app** is a component of a project: a Python package with models, views, and templates for one area of functionality (`blog`, `accounts`, `payments`). A project contains many apps; a well-built app can be reused across projects.

```bash
django-admin startproject mysite .   # once per site
python manage.py startapp blog       # once per feature area
```

⚠️ The trailing `.` in `startproject mysite .` puts files in the current directory. Without it you get `mysite/mysite/` double-nesting, which confuses everyone at least once.

## Project layout, file by file

After `django-admin startproject mysite .` and `python manage.py startapp blog`:

```
.
├── manage.py            # command-line entry point; thin wrapper around django-admin
│                        # that points at your settings. You run everything through it.
├── mysite/              # the project package (site-wide config)
│   ├── __init__.py
│   ├── settings.py      # ALL configuration: database, installed apps, templates, ...
│   ├── urls.py          # root URLconf — the site's table of contents
│   ├── asgi.py          # entry point for ASGI servers (async: uvicorn, daphne)
│   └── wsgi.py          # entry point for WSGI servers (sync: gunicorn) — used in deployment
└── blog/                # an app package
    ├── __init__.py
    ├── admin.py         # register models with the admin site (module 03)
    ├── apps.py          # app configuration class; rarely edited early on
    ├── migrations/      # auto-generated database change scripts (module 02)
    │   └── __init__.py
    ├── models.py        # your data layer (module 02)
    ├── tests.py         # tests for this app (module 10)
    └── views.py         # your request handlers (module 04)
```

Files you'll create yourself as you go: `blog/urls.py`, `blog/forms.py`, and a `templates/` directory.

## settings.py essentials

The settings you'll touch first:

```python
# mysite/settings.py

DEBUG = True             # dev only: detailed error pages. NEVER True in production.

ALLOWED_HOSTS = []       # hostnames the site may serve; must be filled when DEBUG=False

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "blog",              # ← every app YOU create must be added here
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",   # SQLite: zero-setup, fine for learning
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

TEMPLATES = [...]        # where Django looks for templates; see module 05

STATIC_URL = "static/"   # URL prefix for CSS/JS/images

TIME_ZONE = "UTC"        # set to your zone, keep USE_TZ = True
```

⚠️ Forgetting to add your app to `INSTALLED_APPS` is the #1 beginner error. Symptoms: `makemigrations` says "No changes detected", templates aren't found, admin registration silently does nothing.

## The development server

```bash
python manage.py migrate      # first run: create the built-in tables (auth, sessions, ...)
python manage.py runserver    # http://127.0.0.1:8000/
```

`runserver` auto-reloads when you save a Python file. It is single-threaded-ish, unhardened, and for development only — production uses gunicorn/uvicorn (module 10).

Useful variants:

```bash
python manage.py runserver 8080          # different port
python manage.py runserver 0.0.0.0:8000  # accessible from other machines on your LAN
```

## ⚠️ Gotchas

- **`startproject mysite` without the dot** creates `mysite/mysite/settings.py` nesting. Both layouts work; just know which one you have.
- **App not in `INSTALLED_APPS`** → migrations, templates, and admin all silently fail for that app.
- **Editing `settings.py` doesn't always hot-reload** cleanly — restart `runserver` after settings changes.
- **`migrate` before first `runserver`**: skipping it gives you a wall of "unapplied migrations" warnings, and the admin/auth won't work.
- **Virtual environments**: install Django *inside* a venv per project. A global Django install causes version conflicts the moment you have two projects.

## Best practices

- One venv per project; pin versions in `requirements.txt` (`pip freeze > requirements.txt`).
- Keep apps small and focused. "Would this make sense as a standalone component?" is the test.
- Commit `manage.py`, the project package, and apps to git. Do **not** commit `db.sqlite3`, `.venv/`, or `__pycache__/` (put them in `.gitignore`).

## Try it

1. Create a venv, install Django, and scaffold a project called `mysite` with an app called `pages`.
2. Add `pages` to `INSTALLED_APPS`.
3. Run `migrate`, then `runserver`, and visit the rocket page at http://127.0.0.1:8000/.
4. Open every generated file and, without looking at this page, say out loud what each one is for. If you can't, re-read the layout section — this mental map pays off for the rest of the handbook.
