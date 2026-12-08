# 06 — Sessions and Authentication

## The problem: HTTP forgets

HTTP is stateless — every request arrives as a stranger. To keep a user "logged
in" across requests, the server hands the browser a **cookie**, and the browser
sends it back with every subsequent request.

## Cookies vs sessions

- **Cookie**: a small key/value pair stored by the browser. You can set them
  directly (`response.set_cookie("theme", "dark")`), but anything you store is
  visible to and editable by the user.
- **Flask session**: a dict-like object (`from flask import session`) that
  Flask serializes into a **cryptographically signed** cookie. The user can
  *read* the contents (it's only base64-encoded) but cannot *modify* them
  without invalidating the signature.

```python
from flask import session

session["user_id"] = 42     # set
session.get("user_id")      # read (None if absent)
session.pop("user_id", None)  # remove
session.clear()             # log out everything
```

## The secret key

The signature comes from `app.secret_key` (config: `SECRET_KEY`). Rules:

- **Required** for sessions and flash messages.
- Must be long and random in production: `python -c "import secrets; print(secrets.token_hex(32))"`.
- Must come from an environment variable, never hardcoded in committed code.
- If it leaks, attackers can forge sessions (i.e., become any user). If you
  rotate it, all existing sessions are invalidated (everyone logs out).

## Password hashing — never store passwords

Store a **hash**, not the password. Werkzeug (installed with Flask) ships good
defaults:

```python
from werkzeug.security import generate_password_hash, check_password_hash

pw_hash = generate_password_hash("hunter2")      # salted, one-way
check_password_hash(pw_hash, "hunter2")          # True
check_password_hash(pw_hash, "wrong")            # False
```

`generate_password_hash` output includes the algorithm and a random salt, so
two users with the same password get different hashes. There is no "decrypt" —
you can only check candidates. That's the point.

## The login flow

1. **Register**: hash the password, store username + hash.
2. **Login**: look the user up, `check_password_hash`, and on success store
   the user's id in the session: `session["user_id"] = user.id`.
3. **Every request**: views read `session.get("user_id")` to know who's asking.
4. **Logout**: `session.pop("user_id", None)`.

## The `login_required` decorator pattern

Repeating "if not logged in, redirect" in every view is noise. Wrap it once:

```python
from functools import wraps
from flask import redirect, session, url_for

def login_required(view):
    @wraps(view)                       # keeps the view's name/docstring
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapped

@app.route("/dashboard")
@login_required
def dashboard(): ...
```

`@wraps` matters: without it, every wrapped view is named `wrapped`, and Flask
refuses duplicate endpoint names at startup.

## Flask-Login (overview)

For real apps, [Flask-Login](https://flask-login.readthedocs.io/)
(`pip install flask-login`) packages this pattern plus extras — remember-me
cookies, session protection against cookie theft, and a `current_user` proxy:

```python
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user

login_manager = LoginManager(app)
login_manager.login_view = "login"      # where @login_required redirects

class User(UserMixin, db.Model): ...    # UserMixin adds is_authenticated etc.

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# in views:
login_user(user)        # instead of session["user_id"] = ...
logout_user()
current_user.username   # available in views AND templates
```

Understand the manual pattern first (this module's example), then adopt
Flask-Login — the capstone project uses the manual pattern so you can see all
the moving parts.

## ⚠️ Gotchas

- **Session data is readable by the user.** Signed ≠ encrypted. Never put
  secrets (API keys, password hashes) in the session — only the user id and
  harmless preferences.
- **Comparing passwords with `==`** against a stored plain password is the
  cardinal sin. If your database leaks, every user's password (reused
  everywhere, statistically) leaks with it.
- **Hardcoded secret key in a public repo** = anyone can forge admin sessions.
- **Session changes need a response** to reach the browser; setting session
  values in a background thread does nothing.
- Identical error messages matter: return "Invalid username or password" for
  *both* wrong-username and wrong-password, or you leak which usernames exist.
- Session cookies are ~4 KB max — store ids, not objects.

## Best practices

- `SECRET_KEY` from the environment; different per deployment.
- Hash with `generate_password_hash` (or passlib/argon2 for hardened setups).
- One `login_required` decorator (or Flask-Login), applied per protected view.
- Set `session.permanent = True` + `PERMANENT_SESSION_LIFETIME` if you want
  logins to survive browser restarts, and know that the default is
  browser-session-only.

## Try it

1. Run `app.py`, register a user, log in, visit `/dashboard`, log out, and
   confirm `/dashboard` now redirects to login.
2. Open your browser dev tools → Application → Cookies and inspect the
   `session` cookie. Paste its first segment into a base64 decoder — note you
   can read it but the signature stops tampering.
3. Print `generate_password_hash("hello")` twice and observe the different
   salts.
4. Add a `next` parameter so login returns you to the page you originally
   asked for.
