# pytest fixtures shared by all tests in this folder.
# pytest auto-discovers this file — no imports needed in test modules.
# Run: pytest -v
import pytest

from app import create_app


@pytest.fixture()
def app():
    # A fresh app per test, with test config injected via the factory.
    app = create_app({"TESTING": True})
    yield app


@pytest.fixture()
def client(app):
    return app.test_client()
