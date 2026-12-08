# Django Handbook

A practical, module-by-module guide to Django 5.x for developers learning web frameworks. Requires Python 3.10+.

## What is Django?

Django is a **batteries-included** Python web framework. Where micro-frameworks (Flask, FastAPI) give you routing and little else, Django ships with an ORM, an admin interface, an auth system, form handling, a template engine, security middleware (CSRF, clickjacking, XSS protections), migrations, caching, and a test framework — all designed to work together out of the box.

The trade-off: you learn "the Django way" of doing things. The payoff: you build real, secure, database-backed applications very fast, and most decisions have a well-documented default answer.

### The MTV pattern

Django follows **Model–Template–View** (MTV), its variant of MVC:

| Django term | Classic MVC term | Responsibility |
|---|---|---|
| **Model** | Model | Data structure and database access (the ORM) |
| **Template** | View | Presentation — the HTML that gets rendered |
| **View** | Controller | Logic — receives a request, talks to models, returns a response |

The confusing part for newcomers: Django's "view" is MVC's "controller". Once that clicks, everything else follows.

## Installation

```bash
# Create and activate a virtual environment first (always)
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS / Linux

pip install django
python -m django --version    # should print 5.x
```

## Learning roadmap

Work through the modules in order — each builds on the last.

| Module | What you'll learn |
|---|---|
| [01-getting-started](01-getting-started/notes.md) | What Django is, MTV, project vs app, project layout, settings.py, the dev server |
| [02-models-and-orm](02-models-and-orm/notes.md) | Defining models, field types, migrations, queries, relationships, QuerySet laziness, N+1 fixes |
| [03-admin](03-admin/notes.md) | The auto-generated admin site and how to customize it for real workflows |
| [04-urls-and-views](04-urls-and-views/notes.md) | URLconf, path converters, include(), function-based views, request/response, named URLs |
| [05-templates](05-templates/notes.md) | Django template language, tags, filters, inheritance, static files, template organization |
| [06-forms](06-forms/notes.md) | Form and ModelForm, validation, rendering, CSRF, handling POST, widgets |
| [07-auth-and-users](07-auth-and-users/notes.md) | Login/logout, @login_required, the User model, Profile vs custom user, permissions and groups |
| [08-class-based-views](08-class-based-views/notes.md) | CBVs vs FBVs, generic views, mixins, and when each approach wins |
| [09-django-rest-framework](09-django-rest-framework/notes.md) | Building JSON APIs with DRF: serializers, views, routers, auth, the browsable API |
| [10-testing-and-deployment](10-testing-and-deployment/notes.md) | TestCase, the test client, fixtures/factories, and a production deployment checklist |

Then open [`project/`](project/README.md) — a complete, runnable **Blog** application that ties every module together.

## Key commands cheat sheet

```bash
django-admin startproject mysite .   # create a project (the "." avoids double-nesting)
python manage.py startapp blog       # create an app inside the project
python manage.py runserver           # dev server at http://127.0.0.1:8000/
python manage.py makemigrations      # generate migration files from model changes
python manage.py migrate             # apply migrations to the database
python manage.py createsuperuser     # create an admin login
python manage.py shell               # Python shell with Django loaded (great for ORM practice)
python manage.py test                # run the test suite
```

## A note on the example files

Django code is not single-file runnable — models, views, and URLs only work inside a project with settings configured. The `*_example.py` files in each module are **reference snippets meant to live inside a Django app** (the file headers say where). To actually run code, use the `project/` app or a project you scaffold yourself.
