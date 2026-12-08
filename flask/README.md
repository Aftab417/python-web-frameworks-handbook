# Flask Learning Handbook

A hands-on, module-by-module guide to **Flask 3.x** on **Python 3.10+**. Each module
folder contains `notes.md` (the tutorial chapter) plus small runnable examples.
The `project/` folder ties everything together in a complete Task Manager app.

## What is Flask?

Flask is a lightweight ("micro") web framework for Python. It gives you routing,
request/response handling, templating (Jinja2), sessions, and a dev server — and
deliberately *not much else*. Databases, auth, and forms are added via extensions,
so you only carry what you need. That makes Flask ideal for learning how the web
actually works before moving to batteries-included frameworks.

## Install

```bash
# Create and activate a virtual environment first (recommended)
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

pip install flask
```

Extras used in later modules:

```bash
pip install flask-wtf flask-sqlalchemy flask-migrate flask-login pytest python-dotenv waitress
```

## Learning Roadmap

| Module | Topic | One-liner |
|--------|-------|-----------|
| [01-getting-started](01-getting-started/) | Basics | What Flask is, WSGI, minimal app, dev server, debug mode |
| [02-routing-and-views](02-routing-and-views/) | Routing | Routes, dynamic URL converters, HTTP methods, `url_for`, redirects, the request object |
| [03-templates-jinja2](03-templates-jinja2/) | Templates | `render_template`, Jinja2 syntax, template inheritance, static files |
| [04-forms-and-request-data](04-forms-and-request-data/) | Forms | `request.form`, GET vs POST, validation, Flask-WTF, flash messages |
| [05-database-sqlalchemy](05-database-sqlalchemy/) | Database | Flask-SQLAlchemy models, CRUD, queries, relationships, migrations |
| [06-sessions-and-auth](06-sessions-and-auth/) | Auth | Cookies, sessions, password hashing, login flow, `login_required`, Flask-Login |
| [07-blueprints-and-structure](07-blueprints-and-structure/) | Structure | Blueprints, application factory, project layout for larger apps |
| [08-rest-apis](08-rest-apis/) | APIs | JSON responses, REST endpoints, status codes, error handlers |
| [09-testing-and-errors](09-testing-and-errors/) | Testing | Test client, pytest fixtures, custom error pages, logging |
| [10-deployment](10-deployment/) | Deployment | Production servers (gunicorn/waitress), env config, `.env`, Docker |
| [project](project/) | Capstone | Complete Task Manager app: auth + database + blueprints + templates |

Work through the modules in order — each builds on the previous one.

## How to Run Any Example

Every example file has a header comment with its exact run command. In general:

```bash
# Option 1: run the file directly (examples include an app.run() block)
python app.py

# Option 2: use the flask CLI
flask --app app run --debug
```

Then open http://127.0.0.1:5000 in your browser. Stop the server with `Ctrl+C`.

For the capstone project, see [project/README.md](project/README.md).
