# Demonstrates: that a Flask app is "just" a WSGI callable, by calling it
# without any web server using Werkzeug's test client.
# Run: python wsgi_peek.py   (no browser needed — output prints to the console)
from flask import Flask

app = Flask(__name__)


@app.route("/")
def index():
    return "Hello from WSGI land"


if __name__ == "__main__":
    # The test client speaks WSGI directly to the app object — the same
    # interface gunicorn/waitress use in production.
    client = app.test_client()
    response = client.get("/")
    print("Status: ", response.status)          # 200 OK
    print("Headers:", dict(response.headers))
    print("Body:   ", response.get_data(as_text=True))
