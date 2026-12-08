"""Auth blueprint: register, login, logout (handbook modules 04, 06, 07)."""
from functools import wraps

from flask import (
    Blueprint, flash, g, redirect, render_template, request, session, url_for,
)

from app import db
from app.models import User

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.before_app_request
def load_logged_in_user():
    """Before every request, resolve the session's user id to a User object.

    Views and templates can then use g.user instead of hitting the session.
    """
    user_id = session.get("user_id")
    g.user = db.session.get(User, user_id) if user_id else None


def login_required(view):
    """Decorator: redirect anonymous users to the login page (module 06)."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Please log in first.", "error")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        # Server-side validation (module 04) — never trust the browser.
        error = None
        if len(username) < 3:
            error = "Username must be at least 3 characters."
        elif len(password) < 8:
            error = "Password must be at least 8 characters."
        elif db.session.scalar(db.select(User).filter_by(username=username)):
            error = "That username is already taken."

        if error is None:
            user = User(username=username)
            user.set_password(password)   # stores a salted hash, never the password
            db.session.add(user)
            db.session.commit()
            flash("Account created — you can log in now.", "success")
            return redirect(url_for("auth.login"))

        flash(error, "error")

    return render_template("auth/register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = db.session.scalar(db.select(User).filter_by(username=username))
        # One message for both failure modes, so usernames don't leak.
        if user is None or not user.check_password(password):
            flash("Invalid username or password.", "error")
        else:
            session.clear()
            session["user_id"] = user.id   # this is what "logged in" means
            flash(f"Welcome back, {user.username}!", "success")
            return redirect(url_for("tasks.task_list"))

    return render_template("auth/login.html")


@bp.route("/logout")
def logout():
    session.clear()
    flash("Logged out.", "success")
    return redirect(url_for("auth.login"))
