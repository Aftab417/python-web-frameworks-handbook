# Demonstrates: the same signup form built with Flask-WTF — declarative
# validators, automatic CSRF protection, and validate_on_submit().
# Requires: pip install flask-wtf email-validator
# Run: python wtf_app.py   (then open http://127.0.0.1:5000)
from flask import Flask, flash, redirect, render_template_string, url_for
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Email, Length

app = Flask(__name__)
app.secret_key = "dev-only-change-me"   # also signs the CSRF token


class SignupForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    submit = SubmitField("Sign up")


PAGE = """
<!doctype html><meta charset="utf-8"><title>Signup (Flask-WTF)</title>
{% with messages = get_flashed_messages() %}
  {% for message in messages %}<p style="color: green">{{ message }}</p>{% endfor %}
{% endwith %}
<form method="post">
  {{ form.hidden_tag() }}  {# CSRF token — required #}
  <p>{{ form.username.label }} {{ form.username() }}
     {% for e in form.username.errors %}<em style="color:crimson">{{ e }}</em>{% endfor %}</p>
  <p>{{ form.email.label }} {{ form.email() }}
     {% for e in form.email.errors %}<em style="color:crimson">{{ e }}</em>{% endfor %}</p>
  <p>{{ form.submit() }}</p>
</form>
"""


@app.route("/", methods=["GET", "POST"])
def signup():
    form = SignupForm()
    if form.validate_on_submit():        # POST + CSRF ok + validators pass
        flash(f"Welcome aboard, {form.username.data}!")
        return redirect(url_for("signup"))
    return render_template_string(PAGE, form=form)


if __name__ == "__main__":
    app.run(debug=True)
