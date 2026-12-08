# Demonstrates: blueprints + the application factory pattern in one file.
# In a real project each blueprint lives in its own module (see the project/
# folder for the full multi-file version of this exact structure).
# Run: python app.py   (then open http://127.0.0.1:5000)
from flask import Blueprint, Flask, url_for

# --- auth blueprint (would be app/auth.py) --------------------------------
auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login")
def login():
    return "<h1>auth.login</h1><p>This route lives in the auth blueprint.</p>"


@auth_bp.route("/register")
def register():
    # Relative endpoint: ".login" means "login in this same blueprint".
    return f'<h1>auth.register</h1><p>Go to <a href="{url_for(".login")}">login</a>.</p>'


# --- tasks blueprint (would be app/tasks.py) ------------------------------
tasks_bp = Blueprint("tasks", __name__, url_prefix="/tasks")


@tasks_bp.route("/")
def task_list():
    return "<h1>tasks.task_list</h1><p>All tasks would render here.</p>"


@tasks_bp.route("/<int:task_id>")
def task_detail(task_id):
    return f"<h1>tasks.task_detail</h1><p>Task #{task_id}</p>"


# --- application factory (would be app/__init__.py) -----------------------
def create_app(config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev"
    if config:
        app.config.update(config)   # lets tests inject their own settings

    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)

    @app.route("/")
    def index():
        # Blueprint endpoints are "blueprintname.viewname"
        return (
            "<h1>Blueprint demo</h1><ul>"
            f'<li><a href="{url_for("auth.login")}">auth.login</a></li>'
            f'<li><a href="{url_for("auth.register")}">auth.register</a></li>'
            f'<li><a href="{url_for("tasks.task_list")}">tasks.task_list</a></li>'
            f'<li><a href="{url_for("tasks.task_detail", task_id=7)}">tasks.task_detail(7)</a></li>'
            "</ul>"
        )

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
