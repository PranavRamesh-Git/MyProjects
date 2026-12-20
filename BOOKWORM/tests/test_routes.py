def test_unknown_route(client):

    response = client.get("/nonexistent-page")

    assert response.status_code == 404


def test_method_not_allowed(client):

    response = client.post("/api/mybooks")

    assert response.status_code == 405


def test_api_returns_json(client):

    response = client.get("/api/mybooks")

    assert response.is_json


def test_login_returns_html(client):

    response = client.get("/bookworm/login")

    assert response.content_type.startswith("text/html")


def test_follow_redirect(client):

    response = client.get(
        "/bookworm/home",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert response.request.path == "/bookworm/login"
    assert len(response.history) == 1