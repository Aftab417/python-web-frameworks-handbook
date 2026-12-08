# 04 — Forms and Request Data

## The form round-trip

A form has two halves that meet in one route:

1. **GET** — the browser asks for the page; you return HTML containing the form.
2. **POST** — the user submits; the browser sends the fields in the request
   body; you read them, validate, act, and redirect.

```python
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        # validate → save → redirect
        return redirect(url_for("index"))
    return render_template("register.html")
```

## GET vs POST — which and why

- **GET**: reading data. Parameters ride in the URL (`request.args`). Safe to
  bookmark, refresh, cache. Search boxes are GET.
- **POST**: changing data (create/update/delete, login). Fields ride in the
  request body (`request.form`) — not logged in URLs, not bookmarkable, and
  allowed to have side effects.

Rule of thumb: if refreshing the page twice shouldn't do the thing twice, it's
a POST.

## Reading form data

```python
request.form.get("email")            # None if missing — preferred
request.form["email"]                # 400 error if missing
request.form.get("age", type=int)    # None if missing OR not a number
request.form.getlist("tags")         # for checkboxes/multi-selects
```

The HTML `name=` attribute is the key. `<input name="email">` → `request.form["email"]`.
Forgetting `name=` is the #1 reason a field "arrives empty".

## Validation basics (by hand)

Never trust the browser — `required` attributes and JS checks are UX, not
security. Re-validate on the server:

```python
errors = []
username = request.form.get("username", "").strip()
if not username:
    errors.append("Username is required.")
elif len(username) < 3:
    errors.append("Username must be at least 3 characters.")
if errors:
    return render_template("register.html", errors=errors), 400
```

On failure, re-render the form *with the errors and the values the user typed*
so they don't retype everything.

## Flash messages

`flash()` stores a one-time message in the session; the *next* page shows it.
Perfect for "Saved!" or "Wrong password" after a redirect:

```python
from flask import flash

app.secret_key = "dev-only-change-me"   # flash uses the session → key required

flash("Task created!")                  # default category
flash("Bad password.", "error")         # with a category
```

```jinja
{% with messages = get_flashed_messages(with_categories=true) %}
  {% for category, message in messages %}
    <p class="flash {{ category }}">{{ message }}</p>
  {% endfor %}
{% endwith %}
```

Put that snippet in `base.html` once and every page can flash.

## Post/Redirect/Get

After a successful POST, always `redirect(...)`. If you return HTML directly
from a POST, hitting refresh re-submits the form (the browser warns with
"Confirm form resubmission") and creates the record twice.

## Flask-WTF overview

Hand-rolled validation scales poorly. [Flask-WTF](https://flask-wtf.readthedocs.io/)
(`pip install flask-wtf`) wraps WTForms and adds CSRF protection for free:

```python
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length

class RegisterForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8)])
    submit = SubmitField("Register")

@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():        # True only on POST + all validators pass
        ...  # form.username.data etc.
        return redirect(url_for("index"))
    return render_template("register.html", form=form)
```

In the template, `{{ form.hidden_tag() }}` renders the CSRF token, and each
field renders itself: `{{ form.username.label }} {{ form.username() }}`.
Errors live in `form.username.errors`.

**CSRF in one paragraph:** a malicious site can make your logged-in browser
submit a form to *your* app. The CSRF token is a secret embedded in every form
that the attacker can't know, so forged submissions fail. Flask-WTF checks it
automatically — one more reason to use it for any authenticated app.

## ⚠️ Gotchas

- **Missing `name=` attribute** on an input → the field is simply absent from
  `request.form`.
- **`request.form` vs `request.args`**: form body vs query string. A POST form
  with `method="get"` puts everything in `request.args` — check your form's
  `method` attribute when data "isn't arriving".
- **Flash without a secret key** raises `RuntimeError: The session is
  unavailable because no secret key was set`.
- **Flashed messages appear once.** If you flash and *don't* redirect to a page
  that renders them, they queue up and dump out later on some unrelated page.
- With Flask-WTF, forgetting `{{ form.hidden_tag() }}` makes every submission
  fail CSRF validation with a 400.

## Best practices

- Validate on the server, always; treat client-side validation as decoration.
- Post/Redirect/Get after every successful mutation.
- Use flash categories (`success`, `error`) and style them differently.
- Reach for Flask-WTF as soon as a form has more than a field or two.

## Try it

1. Run `app.py`, submit the form empty, and watch server-side errors re-render
   with your input preserved.
2. Submit successfully, then hit refresh — no resubmission warning, because of
   Post/Redirect/Get.
3. Run `wtf_app.py` (`pip install flask-wtf email-validator` first), view the
   page source, and find the hidden CSRF token input.
4. Add an `age` field with `type=int` handling and a server-side "must be 13+"
   rule.
