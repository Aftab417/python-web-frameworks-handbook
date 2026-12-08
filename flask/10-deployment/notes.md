# 10 — Deployment

## The dev server is not a production server

`app.run()` / `flask run` exists for development: single process, poor
concurrency, not security-hardened, and it says so on startup ("WARNING: This
is a development server"). Production means a real **WSGI server** in front of
your app — remember module 01: your `app` object speaks WSGI, so any WSGI
server can host it unchanged.

## Production WSGI servers

### gunicorn (Linux/macOS — the default choice)

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 "app:create_app()"   # factory
gunicorn -w 4 -b 0.0.0.0:8000 app:app             # module-level app
```

`-w 4` runs 4 worker processes (rule of thumb: `2 × CPU cores + 1`). Gunicorn
is fork-based and **does not run on native Windows** — use it inside Docker/WSL,
or use waitress:

### waitress (pure Python, runs on Windows)

```bash
pip install waitress
waitress-serve --listen=0.0.0.0:8000 --call app:create_app   # factory
waitress-serve --listen=0.0.0.0:8000 app:app                 # plain app
```

Or from Python (`serve.py`):

```python
from waitress import serve
from app import create_app
serve(create_app(), host="0.0.0.0", port=8000)
```

In real deployments a **reverse proxy** (nginx, Caddy, or your platform's load
balancer) usually sits in front, terminating HTTPS and serving static files.

## Environment-based configuration

The same code must run in dev and prod with different settings. The rule:
**config comes from the environment, secrets never live in git.**

```python
import os

app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]          # crash if missing — good!
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL", "sqlite:///dev.db"                       # safe dev default
)
```

Crashing at startup when `SECRET_KEY` is missing beats silently running with a
guessable default.

## `.env` files with python-dotenv

Exporting variables by hand is tedious in dev. Put them in a `.env` file:

```text
# .env — NEVER commit this file (.gitignore it)
SECRET_KEY=paste-output-of-secrets.token_hex-here
DATABASE_URL=sqlite:///dev.db
```

```python
from dotenv import load_dotenv
load_dotenv()            # reads .env into os.environ; call before reading config
```

`pip install python-dotenv` — and if it's installed, the `flask` CLI loads
`.env` automatically. Commit a `.env.example` with the keys but fake values so
teammates know what to set.

## Debug mode OFF — non-negotiable

Debug mode in production = remote code execution for anyone who triggers an
error, plus your config and code in every traceback. Ensure:

- You start the app with a WSGI server (which never enables debug), not
  `app.run(debug=True)`.
- No `FLASK_DEBUG=1` in the production environment.

A production checklist:

- [ ] Debug off
- [ ] Strong `SECRET_KEY` from the environment
- [ ] Real database (Postgres/MySQL), not the dev SQLite file
- [ ] HTTPS (via the reverse proxy / platform)
- [ ] Logging to stdout, collected by the platform
- [ ] `pip freeze`-pinned `requirements.txt`

## A brief Docker example

Docker packages your app + Python + dependencies into an image that runs the
same everywhere:

```dockerfile
# Dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

COPY . .

EXPOSE 8000
# gunicorn works here even on a Windows host — the container is Linux
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "app:create_app()"]
```

```bash
docker build -t my-flask-app .
docker run -p 8000:8000 --env-file .env my-flask-app
```

Pass secrets with `--env-file`/`-e`, never `COPY` a `.env` into the image.

## ⚠️ Gotchas

- **gunicorn on Windows** fails with `ModuleNotFoundError: No module named
  'fcntl'` — it's Unix-only. Waitress is the Windows answer (or Docker/WSL).
- **`0.0.0.0` vs `127.0.0.1`**: production servers bind `0.0.0.0` (all
  interfaces) so the proxy/network can reach them; `127.0.0.1` is
  localhost-only.
- **SQLite in production** breaks under concurrent writers (multiple gunicorn
  workers). Fine for a single-user tool; use Postgres for anything multi-user.
- **Committing `.env`** — the most common secret leak on GitHub. `.gitignore`
  it *before* the first commit; rotate anything that ever landed in history.
- Behind a reverse proxy, `request.remote_addr` shows the proxy's IP; fix with
  Werkzeug's `ProxyFix` middleware when you need real client IPs.

## Best practices

- Waitress for native-Windows hosting; gunicorn everywhere else.
- Twelve-factor style: config in env vars, logs to stdout, stateless processes.
- Keep a `.env.example` in git and a real `.env` out of it.
- Generate the production secret key once:
  `python -c "import secrets; print(secrets.token_hex(32))"`.

## Try it

1. Run `python serve.py` and confirm the app is served by waitress on
   port 8000 — note there's no debug warning banner and no auto-reload.
2. Create a `.env` with a `SECRET_KEY` and `APP_MESSAGE`, run again, and see
   the config-driven values appear at `/` and `/config`.
3. Delete `SECRET_KEY` from `.env` and confirm the app refuses to start.
4. If you have Docker: build the Dockerfile above around any earlier module's
   app and run it with `-p 8000:8000`.
