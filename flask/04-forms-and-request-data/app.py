# Demonstrates: manual form handling — GET vs POST, request.form, server-side
# validation, flash messages, and the Post/Redirect/Get pattern.
# Run: python app.py   (then open http://127.0.0.1:5000)
# (Uses render_template_string so the example stays in one file; real apps
#  put this HTML in templates/ — see module 03.)
from flask import Flask, flash, redirect, render_template_string, request, url_for

app = Flask(__name__)
app.secret_key = "dev-only-change-me"   # required for flash/session

PAGE = """
<!doctype html><meta charset="utf-8"><title>Signup</title>
{% with messages = get_flashed_messages(with_categories=true) %}
  {% for category, message in messages %}
    <p style="color: {{ 'green' if category == 'success' else 'crimson' }}">{{ message }}</p>
  {% endfor %}
{% endwith %}
{% for e in errors %}<p style="color: crimson">{{ e }}</p>{% endfor %}
<form method="post">
  <label>Username <input name="username" value="{{ username }}"></label><br>
  <label>Email <input name="email" value="{{ email }}"></label><br>
  <button>Sign up</button>
</form>
<p>Signups so far: {{ signups }}</p>
"""

SIGNUPS = []


@app.route("/", methods=["GET", "POST"])
def signup():
    errors = []
    username = ""
    email = ""

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()

        if len(username) < 3:
            errors.append("Username must be at least 3 characters.")
        if "@" not in email:
            errors.append("That doesn't look like an email address.")

        if not errors:
            SIGNUPS.append(username)
            flash(f"Welcome aboard, {username}!", "success")
            return redirect(url_for("signup"))   # Post/Redirect/Get

    return render_template_string(
        PAGE, errors=errors, username=username, email=email, signups=len(SIGNUPS)
    )


if __name__ == "__main__":
    app.run(debug=True)
