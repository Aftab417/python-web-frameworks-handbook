# Demonstrates: serving a Flask app with waitress (a production WSGI server
# that runs on Windows), with config loaded from environment / .env.
# Requires: pip install waitress python-dotenv
# Setup:    copy .env.example to .env and fill in the values
# Run:      python serve.py     (then open http://127.0.0.1:8000)
import os

from dotenv import load_dotenv
from flask import Flask
from waitress import serve

load_dotenv()   # pull .env into os.environ before reading any config


def create_app():
    app = Flask(__name__)

    # Fail fast if the secret is missing — better than a guessable default.
    secret = os.environ.get("SECRET_KEY")
    if not secret:
        raise RuntimeError(
            "SECRET_KEY is not set. Copy .env.example to .env and generate one with:\n"
            '  python -c "import secrets; print(secrets.token_hex(32))"'
        )
    app.config["SECRET_KEY"] = secret
    app.config["APP_MESSAGE"] = os.environ.get("APP_MESSAGE", "(APP_MESSAGE not set)")

    @app.route("/")
    def index():
        return f"<h1>Served by waitress</h1><p>{app.config['APP_MESSAGE']}</p>"

    @app.route("/config")
    def show_config():
        # Never expose real config in production — demo only.
        return {
            "debug": app.debug,                      # False: no dev server here
            "message": app.config["APP_MESSAGE"],
            "secret_key_set": bool(app.config["SECRET_KEY"]),
        }

    return app


if __name__ == "__main__":
    print("Serving on http://127.0.0.1:8000 (Ctrl+C to stop)")
    serve(create_app(), host="127.0.0.1", port=8000)
