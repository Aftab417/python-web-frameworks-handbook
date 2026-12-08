# 07 — Blueprints and Application Structure

## The single-file ceiling

Every example so far lived in one `app.py`. That works until roughly the point
where auth routes, task routes, admin routes, models, and forms all elbow each
other in a 500-line file. Two Flask features fix this: **blueprints** (group
related routes) and the **application factory** (build the app from parts).

## Blueprints

A blueprint is a *recording* of routes (and templates, static files, error
handlers) that gets replayed onto an app when registered:

```python
# auth.py
from flask import Blueprint

bp = Blueprint("auth", __name__, url_prefix="/auth")

@bp.route("/login")
def login():
    return "login page"
```

```python
# app.py
from auth import bp as auth_bp
app.register_blueprint(auth_bp)
# the login view now lives at /auth/login
```

Key points:

- The first argument (`"auth"`) is the blueprint's name; endpoint names become
  `auth.login`, so `url_for("auth.login")` — **note the dot**.
- `url_prefix` prepends a path to every route in the blueprint.
- Within the same blueprint you can use a relative endpoint:
  `url_for(".login")`.
- Blueprints can be registered on any app — that's what makes them reusable
  and testable.

## The application factory pattern

Instead of a module-level `app = Flask(__name__)`, define a function that
builds and returns the app:

```python
# app/__init__.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()          # created WITHOUT an app (deferred init)

def create_app(config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
    if config:
        app.config.update(config)      # tests override here

    db.init_app(app)                   # bind extension to THIS app

    from app.auth import bp as auth_bp
    from app.tasks import bp as tasks_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)

    return app
```

Why bother?

1. **Testing** — each test can create a fresh app with test config (in-memory
   DB, `TESTING=True`). A module-level app is a global you can't rebuild.
2. **Configuration** — dev, test, and prod apps from the same code.
3. **Avoiding circular imports** — extensions (`db`) live unbound at module
   level; blueprints import `db`, the factory imports blueprints, nobody
   imports the app while it's half-built.

Run a factory app with:

```bash
flask --app app run --debug        # Flask auto-detects create_app in app/
# or a run.py:  from app import create_app; app = create_app(); app.run()
```

## Recommended layout for a larger app

```text
myproject/
├── run.py                  # dev entry point: creates and runs the app
├── requirements.txt
├── .env                    # secrets (never committed)
└── app/
    ├── __init__.py         # create_app() factory + extension objects
    ├── models.py           # SQLAlchemy models
    ├── auth.py             # auth blueprint (or auth/ package if it grows)
    ├── tasks.py            # feature blueprint
    ├── templates/
    │   ├── base.html
    │   ├── auth/login.html
    │   └── tasks/list.html
    └── static/
        └── style.css
```

Split by *feature* (auth, tasks, admin), not by *kind* (all-routes.py,
all-forms.py). The capstone `project/` folder implements exactly this layout.

## ⚠️ Gotchas

- **`url_for("login")` breaks after moving a view into a blueprint** — it's
  `url_for("auth.login")` now. This bites every template you wrote earlier.
- **Circular imports**: `app/__init__.py` imports `auth.py`, which imports `db`
  from `app/__init__.py`. This works *only* because the blueprint import
  happens inside `create_app()` (after `db` exists) — move it to the top of the
  file and Python explodes. Import blueprints inside the factory.
- **Registering the same blueprint twice** raises an error unless you give the
  second registration a different `name=`.
- **`current_app`**: inside blueprint code there is no `app` variable. Use
  `from flask import current_app` to reach the active app (config, logger).
- Templates are looked up across all registered folders; two blueprints with a
  `templates/index.html` will shadow each other. Namespacing with
  subfolders (`templates/auth/login.html`) avoids the ambiguity.

## Best practices

- Start single-file; refactor to blueprints + factory when the file stops
  fitting in your head (or the moment you add tests).
- One blueprint per feature area; `url_prefix` for natural URL grouping.
- Extensions instantiated at module level, bound with `.init_app(app)` inside
  the factory.
- Keep `create_app()` small: config, extensions, blueprints, return.

## Try it

1. Run `python app.py` and visit `/`, `/auth/login`, and `/tasks/`.
2. Add a `logout` view to the auth blueprint and link to it from the home page
   with `url_for("auth.logout")`.
3. Add a second registration of the tasks blueprint under `/todo` with
   `app.register_blueprint(tasks_bp, url_prefix="/todo", name="todo")` and
   observe both URL sets working.
4. Study `project/` — it's this module's layout, fully fleshed out.
