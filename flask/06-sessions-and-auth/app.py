# Demonstrates: a complete manual auth flow — register, login, logout,
# password hashing with werkzeug.security, sessions, and a login_required
# decorator. Users are kept in an in-memory dict to stay focused on auth
# (module 05 shows how to store them in a database instead).
# Run: python app.py   (then open http://127.0.0.1:5000)
from functools import wraps

from flask import (
    Flask, flash, redirect, render_template_string, request, session, url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = "dev-only-change-me"   # from the environment in real apps!

USERS = {}   # username -> password hash


def login_required(view):
    """Redirect to login if no user is in the session."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "username" not in session:
            flash("Please log in first.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


LAYOUT = """
<!doctype html><meta charset="utf-8"><title>{{ title }}</title>
<p>
  {% if session.get('username') %}
    Logged in as <b>{{ session['username'] }}</b> —
    <a href="{{ url_for('dashboard') }}">dashboard</a> |
    <a href="{{ url_for('logout') }}">logout</a>
  {% else %}
    <a href="{{ url_for('register') }}">register</a> |
    <a href="{{ url_for('login') }}">login</a>
  {% endif %}
</p>
{% with messages = get_flashed_messages(with_categories=true) %}
  {% for category, message in messages %}
    <p style="color: {{ 'green' if category == 'success' else 'crimson' }}">{{ message }}</p>
  {% endfor %}
{% endwith %}
{{ body|safe }}
"""

AUTH_FORM = """
<form method="post">
  <label>Username <input name="username"></label><br>
  <label>Password <input name="password" type="password"></label><br>
  <button>{0}</button>
</form>
"""


def page(title, body):
    return render_template_string(LAYOUT, title=title, body=body)


@app.route("/")
def index():
    return page("Home", "<h1>Auth demo</h1><p>Register, log in, then visit the dashboard.</p>")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password:
            flash("Username and password are required.", "error")
        elif username in USERS:
            flash("That username is taken.", "error")
        else:
            # Store a salted hash — never the password itself.
            USERS[username] = generate_password_hash(password)
            flash("Registered! You can log in now.", "success")
            return redirect(url_for("login"))
    return page("Register", "<h1>Register</h1>" + AUTH_FORM.format("Register"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        pw_hash = USERS.get(username)
        # Same message for unknown user and wrong password (no username leaks).
        if pw_hash is None or not check_password_hash(pw_hash, password):
            flash("Invalid username or password.", "error")
        else:
            session["username"] = username   # this is "being logged in"
            flash("Logged in.", "success")
            return redirect(url_for("dashboard"))
    return page("Login", "<h1>Login</h1>" + AUTH_FORM.format("Log in"))


@app.route("/dashboard")
@login_required
def dashboard():
    return page("Dashboard", f"<h1>Secret dashboard</h1><p>Only {session['username']} can see this.</p>")


@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("Logged out.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
