# Demonstrates: dynamic routes, converters, HTTP methods, url_for, redirects,
# and reading query parameters from the request object.
# Run: python app.py   (then open http://127.0.0.1:5000)
from flask import Flask, redirect, request, url_for

app = Flask(__name__)


@app.route("/")
def index():
    # Build links with url_for so they never go stale.
    return (
        "<h1>Routing demo</h1><ul>"
        f'<li><a href="{url_for("profile", username="ada")}">/user/ada</a></li>'
        f'<li><a href="{url_for("post", post_id=42)}">/post/42</a></li>'
        f'<li><a href="{url_for("search", q="flask", page=2)}">/search?q=flask&page=2</a></li>'
        f'<li><a href="{url_for("old_home")}">/old-home (redirects here)</a></li>'
        "</ul>"
    )


@app.route("/user/<username>")
def profile(username):
    return f"Profile page for <b>{username}</b>"


@app.route("/post/<int:post_id>")
def post(post_id):
    # post_id is a real int; /post/abc never reaches this code (404).
    return f"Post #{post_id} (next: <a href='{url_for('post', post_id=post_id + 1)}'>#{post_id + 1}</a>)"


@app.route("/search")
def search():
    q = request.args.get("q", "")
    page = request.args.get("page", 1, type=int)
    return f"Searching for {q!r}, page {page}"


@app.get("/ping")           # shortcut decorator: GET only
def ping():
    return "pong"


@app.route("/echo", methods=["GET", "POST"])
def echo():
    if request.method == "POST":
        return f"You POSTed: {request.form.get('message', '(nothing)')}"
    return (
        '<form method="post">'
        '<input name="message" placeholder="type something">'
        "<button>POST it</button></form>"
    )


@app.route("/old-home")
def old_home():
    return redirect(url_for("index"))   # 302 redirect


if __name__ == "__main__":
    app.run(debug=True)
