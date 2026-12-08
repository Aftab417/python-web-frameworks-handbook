# 05 — Databases with Flask-SQLAlchemy

## Why an ORM?

You *could* write raw SQL with `sqlite3`, but an ORM (Object-Relational Mapper)
maps database rows to Python objects, handles connections and transactions, and
protects you from SQL injection by parameterizing everything. **SQLAlchemy** is
the standard Python ORM; **Flask-SQLAlchemy** (`pip install flask-sqlalchemy`)
wires it into Flask's config and app context.

This module targets **Flask-SQLAlchemy 3.x**, which follows SQLAlchemy 2.0
style.

## Setup

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///demo.db"
db = SQLAlchemy(app)
```

- `sqlite:///demo.db` — a file-based database, zero setup, perfect for
  learning. Flask-SQLAlchemy puts it in the app's `instance/` folder.
- For Postgres later: `postgresql://user:pass@localhost/dbname`. Only the URI
  changes; your models and queries don't.

## Models

A model is a class; each attribute is a column:

```python
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    def __repr__(self):
        return f"<User {self.username}>"
```

Create the tables once (inside an app context — see gotchas):

```python
with app.app_context():
    db.create_all()
```

> SQLAlchemy 2.0 also offers a typed style (`Mapped[int]`, `mapped_column`) —
> you'll see it in modern codebases. The `db.Column` style above is still fully
> supported and easier to start with.

## CRUD

```python
# CREATE
u = User(username="ada", email="ada@example.com")
db.session.add(u)
db.session.commit()          # nothing hits the DB until commit

# READ
user = db.session.get(User, 1)                       # by primary key
user = db.session.scalar(db.select(User).filter_by(username="ada"))
users = db.session.scalars(db.select(User).order_by(User.username)).all()

# UPDATE — just mutate and commit
user.email = "ada@newhost.com"
db.session.commit()

# DELETE
db.session.delete(user)
db.session.commit()
```

### Queries you'll actually use

```python
stmt = db.select(User).where(User.username.like("a%")).order_by(User.id)
users = db.session.scalars(stmt).all()

count = db.session.scalar(db.select(db.func.count(User.id)))

# get-or-404, great inside views:
user = db.get_or_404(User, user_id)
first = db.first_or_404(db.select(User).filter_by(username=name))
```

You may also see the legacy `User.query.filter_by(...).all()` style in older
tutorials. It still works, but `db.select()` is the current recommended API —
learn that one.

## Relationships

One user has many posts:

```python
class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

class User(db.Model):
    ...
    posts = db.relationship("Post", backref="author", lazy=True)
```

- `db.ForeignKey("user.id")` — the *table* name (lowercase by default), not the
  class name.
- `backref="author"` creates the reverse attribute: `post.author` gives the
  User, `user.posts` gives the list of Posts.

```python
p = Post(title="Hello", author=ada)   # backref lets you assign the object
db.session.add(p)
db.session.commit()
ada.posts                              # [<Post 1>]
```

## Migrations with Flask-Migrate (overview)

`db.create_all()` creates missing tables but **never alters existing ones**.
Add a column to a model and the database won't change. In real projects use
[Flask-Migrate](https://flask-migrate.readthedocs.io/) (`pip install flask-migrate`),
which wraps Alembic:

```python
from flask_migrate import Migrate
migrate = Migrate(app, db)
```

```bash
flask --app app db init        # once: creates migrations/
flask --app app db migrate -m "add email column"   # autogenerate a migration
flask --app app db upgrade     # apply it to the database
```

Each schema change becomes a versioned script you can apply, share via git, and
roll back (`flask db downgrade`).

## ⚠️ Gotchas

- **`RuntimeError: Working outside of application context`** — DB work outside
  a request (scripts, shell) must be wrapped in `with app.app_context():`.
- **Forgetting `db.session.commit()`** — adds/updates/deletes silently vanish
  when the request ends.
- **`db.create_all()` doesn't migrate.** New column not appearing? That's why.
  During early experiments, delete the `.db` file and re-create; in real apps,
  use Flask-Migrate.
- **Can't find your SQLite file?** Flask-SQLAlchemy 3.x creates it inside the
  `instance/` folder next to your app, not the current directory.
- **ForeignKey takes the table name** (`"user.id"`), while `relationship` takes
  the class name (`"Post"`). Mixing them up is a classic error.

## Best practices

- One `db.session.commit()` per logical operation; let Flask-SQLAlchemy handle
  sessions per request.
- Use `db.get_or_404` in views instead of manual None checks.
- Adopt Flask-Migrate as soon as your schema will evolve (i.e., always, for
  real projects).
- Keep model classes in their own module (`models.py`) — see module 07.

## Try it

1. Run `app.py`, then open the printed routes: create a few users via `/add/<name>`,
   list them at `/`, delete one at `/delete/<id>`.
2. Run `relationships.py` and follow the console output showing `post.author`
   and `user.posts` in both directions.
3. Add a `done = db.Column(db.Boolean, default=False)` column to a model,
   observe that the existing DB doesn't change, then fix it by deleting the
   `.db` file (and read up on `flask db migrate` for the grown-up fix).
