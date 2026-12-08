# Demonstrates: testing routes, query params, and error handlers with the
# Flask test client and pytest fixtures (see conftest.py).
# Run: pytest -v
def test_home_ok(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Welcome" in response.get_data(as_text=True)


def test_greet_with_name(client):
    response = client.get("/greet?name=Ada")
    assert response.status_code == 200
    assert "Hello, Ada!" in response.get_data(as_text=True)


def test_greet_requires_name(client):
    response = client.get("/greet")
    assert response.status_code == 400
    assert "name is required" in response.get_data(as_text=True)


def test_custom_404_page(client):
    response = client.get("/definitely-not-a-page")
    assert response.status_code == 404
    assert "nothing here" in response.get_data(as_text=True)


def test_500_handler(app, client):
    # TESTING=True re-raises exceptions into the test; turn that off here so
    # the request goes through the registered 500 handler instead.
    app.config["TESTING"] = False
    response = client.get("/boom")
    assert response.status_code == 500
    assert "something broke" in response.get_data(as_text=True)
