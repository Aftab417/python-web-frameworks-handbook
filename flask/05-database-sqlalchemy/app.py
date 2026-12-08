# Demonstrates: Flask-SQLAlchemy setup, a model, and CRUD through routes.
# Requires: pip install flask-sqlalchemy
# Run: python app.py   (then open http://127.0.0.1:5000)
# The SQLite file is created in the instance/ folder automatically.
from flask import Flask, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///crud_demo.db"
db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)

    def __repr__(self):
        return f"<User {self.username}>"


@app.route("/")
def index():
    users = db.session.scalars(db.select(User).order_by(User.id)).all()
    rows = "".join(
        f"<li>#{u.id} {u.username} — "
        f'<a href="{url_for("delete_user", user_id=u.id)}">delete</a></li>'
        for u in users
    )
    return (
        f"<h1>Users ({len(users)})</h1><ul>{rows or '<li>(none yet)</li>'}</ul>"
        "<p>Add one by visiting <code>/add/&lt;name&gt;</code>, e.g. "
        f'<a href="{url_for("add_user", username="ada")}">/add/ada</a></p>'
    )


@app.route("/add/<username>")
def add_user(username):
    # CREATE (a GET route only for demo simplicity — real apps use POST)
    db.session.add(User(username=username))
    db.session.commit()
    return redirect(url_for("index"))


@app.route("/rename/<int:user_id>/<new_name>")
def rename_user(user_id, new_name):
    # UPDATE: fetch, mutate, commit
    user = db.get_or_404(User, user_id)
    user.username = new_name
    db.session.commit()
    return redirect(url_for("index"))


@app.route("/delete/<int:user_id>")
def delete_user(user_id):
    user = db.get_or_404(User, user_id)
    db.session.delete(user)
    db.session.commit()
    return redirect(url_for("index"))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()      # create tables that don't exist yet
    app.run(debug=True)
