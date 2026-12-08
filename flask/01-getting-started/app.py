# Demonstrates: the minimal Flask app — one route, dev server, debug mode.
# Run: python app.py   (then open http://127.0.0.1:5000)
from flask import Flask

app = Flask(__name__)


@app.route("/")
def index():
    return "Hello, Flask! Edit this string, save, and watch the auto-reload."


@app.route("/about")
def about():
    # Returning HTML in a string works; module 03 replaces this with templates.
    return "<h1>About</h1><p>A minimal Flask 3.x application.</p>"


if __name__ == "__main__":
    # debug=True enables auto-reload + the in-browser debugger. Dev only!
    app.run(debug=True)
