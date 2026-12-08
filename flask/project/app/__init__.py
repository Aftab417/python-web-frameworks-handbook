"""Application factory for the Task Manager (handbook module 07)."""
import os

from flask import Flask, redirect, render_template, url_for
from flask_sqlalchemy import SQLAlchemy

# Extension object created unbound; bound to the app inside create_app().
db = SQLAlchemy()


def create_app(config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///taskmanager.db"
    if config:
        app.config.update(config)   # lets tests override settings

    db.init_app(app)

    # Imported here (not at module top) to avoid circular imports: these
    # modules import `db` from this package.
    from app.auth import bp as auth_bp
    from app.tasks import bp as tasks_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)

    @app.route("/")
    def index():
        return redirect(url_for("tasks.task_list"))

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template("404.html"), 404

    with app.app_context():
        db.create_all()   # creates instance/taskmanager.db on first run

    return app
