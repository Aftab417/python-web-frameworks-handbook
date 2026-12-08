# Demonstrates: a one-to-many relationship (User -> Posts) with backref,
# run as a console script — no browser needed.
# Requires: pip install flask-sqlalchemy
# Run: python relationships.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///"   # in-memory, throwaway
db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    # 'backref' adds a .author attribute to Post pointing back at the User
    posts = db.relationship("Post", backref="author", lazy=True)


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    # ForeignKey references the TABLE name ("user"), not the class name
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        ada = User(username="ada")
        db.session.add(ada)
        db.session.add_all([
            Post(title="Notes on the Analytical Engine", author=ada),
            Post(title="On algorithms", author=ada),
        ])
        db.session.commit()

        # Forward direction: user -> posts
        print(f"{ada.username} wrote {len(ada.posts)} posts:")
        for post in ada.posts:
            print(" -", post.title)

        # Reverse direction via backref: post -> author
        first = db.session.scalar(db.select(Post).order_by(Post.id))
        print(f"{first.title!r} was written by {first.author.username}")

        # Join query: all posts by username
        stmt = db.select(Post).join(User).where(User.username == "ada")
        print("Join found:", [p.title for p in db.session.scalars(stmt)])
