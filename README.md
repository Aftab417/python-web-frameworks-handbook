# Python Web Frameworks Handbook

A hands-on learning handbook for the three major Python web frameworks: **Flask**, **FastAPI**, and **Django**.

Each framework gets 10 modules of notes and runnable examples, a capstone project that ties the modules together, and a compiled PDF handbook.

## What's inside

| # | [Flask](flask/) | [FastAPI](fastapi/) | [Django](django/) |
|---|---|---|---|
| 01 | Getting started | Getting started | Getting started |
| 02 | Routing and views | Path and query parameters | Models and the ORM |
| 03 | Templates (Jinja2) | Pydantic models | Admin |
| 04 | Forms and request data | Request body and responses | URLs and views |
| 05 | Database with SQLAlchemy | Dependency injection | Templates |
| 06 | Sessions and auth | Database with SQLAlchemy | Forms |
| 07 | Blueprints and project structure | Auth with JWT | Auth and users |
| 08 | REST APIs | Middleware, CORS, background tasks | Class-based views |
| 09 | Testing and error handling | Testing | Django REST Framework |
| 10 | Deployment | WebSockets and deployment | Testing and deployment |
| Project | [Task Manager](flask/project/): users, login, per-user tasks, blueprints, app factory | [Notes API](fastapi/project/): SQLAlchemy 2.0, SQLite, JWT auth, per-user notes | [Blog](django/project/): posts, tags, comments, auth, customized admin |
| PDF | [Flask-Handbook.pdf](Flask-Handbook.pdf) | [FastAPI-Handbook.pdf](FastAPI-Handbook.pdf) | [Django-Handbook.pdf](Django-Handbook.pdf) |

Each framework folder also has its own `README.md` with an overview and the detailed roadmap.

## How this handbook is organized

Each framework has its own folder with the same layout:

```
<framework>/
├── README.md              # Framework overview + learning roadmap
├── 01-<module>/           # Numbered modules, in learning order
│   ├── notes.md           # Concepts, explanations, gotchas
│   └── *.py               # Small runnable examples for that module
├── 02-<module>/
│   └── ...
└── project/               # A complete example application
    ├── README.md          # How to run it + what it demonstrates
    └── ...
```

## Suggested learning path

1. **Flask first** — smallest surface area, teaches you the core ideas of web development in Python (routing, requests/responses, templates, sessions) without much magic.
2. **FastAPI second** — modern async APIs, type hints, Pydantic validation, auto docs. Builds on what Flask taught you.
3. **Django last** — the "batteries included" full-stack framework. Once you know what routing, ORM, auth, and admin tooling are for, Django's conventions make sense fast.

## Which framework for which job?

| | Flask | FastAPI | Django |
|---|---|---|---|
| Best for | Small apps, learning, prototypes, microservices | REST APIs, async services, ML model serving | Full-stack sites, CMS, apps with admin/auth needs |
| Style | Micro, unopinionated | Micro, type-driven, async-first | Batteries included, convention-driven |
| ORM | Bring your own (SQLAlchemy) | Bring your own (SQLAlchemy/SQLModel) | Built-in Django ORM |
| Admin UI | No | No | Built-in |
| Auto API docs | No | Yes (Swagger/ReDoc) | Via DRF + extensions |
| Async support | Limited | First-class | Supported (ASGI) |

## Prerequisites

- Python 3.10+ installed (`python --version`)
- Basic Python: functions, classes, decorators, dicts
- A terminal and a code editor

Each module's `notes.md` is self-contained — read it, then run the code files alongside it.

## Running the examples

Use a separate virtual environment for each framework so their dependencies don't clash:

```bash
cd flask/project              # or fastapi/project, django/project
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
```

Then follow the project's own `README.md` to run it. The same environment runs most module examples. A few modules need extra packages:

| Module | Extra packages |
|---|---|
| Flask 04: Forms and request data | `flask-wtf`, `email-validator` |
| Flask 09: Testing and error handling | `pytest` |
| Flask 10: Deployment | `python-dotenv`, `waitress` (Windows) or `gunicorn` (Linux/macOS) |
| Django 09: Django REST Framework | `djangorestframework` |
