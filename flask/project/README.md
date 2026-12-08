# Task Manager — Capstone Project

A complete Flask web app that ties every handbook module together: user
registration and login, per-user tasks with create/edit/delete/complete,
flash messages, blueprints, and an application factory.

## Setup

```bash
cd project
python -m venv .venv
.venv\Scripts\activate        # Windows (source .venv/bin/activate on macOS/Linux)
pip install -r requirements.txt
```

Optional: set a real secret key (a dev default is used otherwise):

```bash
set SECRET_KEY=your-random-hex   # Windows cmd
$env:SECRET_KEY="your-random-hex"  # PowerShell
```

## Run

```bash
python run.py
# or: flask --app app run --debug
```

Open http://127.0.0.1:5000, register a user, and start adding tasks.
The SQLite database is created automatically in `instance/taskmanager.db`.

## Project layout

```text
project/
├── run.py                    # dev entry point
├── requirements.txt
└── app/
    ├── __init__.py           # create_app() factory, db extension
    ├── models.py             # User and Task models
    ├── auth.py               # auth blueprint: register/login/logout
    ├── tasks.py              # tasks blueprint: CRUD + toggle complete
    ├── templates/
    │   ├── base.html         # layout, nav, flash messages
    │   ├── auth/
    │   │   ├── login.html
    │   │   └── register.html
    │   └── tasks/
    │       ├── list.html     # task list + quick-add form
    │       └── form.html     # shared create/edit form
    └── static/
        └── style.css
```

## Feature → module map

| Feature | Where in the code | Handbook module |
|---------|-------------------|-----------------|
| Routes, `url_for`, redirects | all blueprints | 02 — Routing and Views |
| Template inheritance, Jinja loops/conditionals | `templates/` | 03 — Templates |
| Form handling, validation, flash messages | `auth.py`, `tasks.py`, templates | 04 — Forms |
| Models, CRUD, relationship (User→Tasks) | `models.py`, `tasks.py` | 05 — Database |
| Sessions, password hashing, `login_required` | `auth.py` | 06 — Sessions and Auth |
| Blueprints + application factory | `app/__init__.py`, `auth.py`, `tasks.py` | 07 — Blueprints |
| Custom 404 error page | `app/__init__.py` | 09 — Testing and Errors |
| `SECRET_KEY` from environment | `app/__init__.py` | 10 — Deployment |

## Ideas to extend it (exercises)

- Add due dates to tasks and sort by them (module 05).
- Convert the auth code to Flask-Login (module 06).
- Add a JSON API at `/api/tasks` (module 08).
- Write pytest tests using the factory (module 09).
- Serve it with waitress (module 10).
