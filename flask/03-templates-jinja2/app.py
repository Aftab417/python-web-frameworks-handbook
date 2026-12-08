# Demonstrates: render_template, passing variables, template inheritance,
# Jinja2 loops/conditionals/filters, and serving static files.
# Run: python app.py   (then open http://127.0.0.1:5000)
from flask import Flask, render_template

app = Flask(__name__)

TASKS = [
    {"title": "Read module 03 notes", "done": True},
    {"title": "Build a base template", "done": True},
    {"title": "Try the exercises", "done": False},
]


@app.route("/")
def index():
    return render_template("index.html", name="Ada", tasks=TASKS)


@app.route("/about")
def about():
    return render_template(
        "about.html",
        description="A tiny app showing Jinja2 template inheritance.",
        evil_input="<script>alert('xss')</script>",  # auto-escaped by Jinja
    )


if __name__ == "__main__":
    app.run(debug=True)
