from werkzeug.security import generate_password_hash


def test_login_page(client):

    response = client.get("/bookworm/login")

    assert response.status_code == 200


def test_register_page(client):

    response = client.get("/bookworm/register")

    assert response.status_code == 200


def test_home_requires_login(client):

    response = client.get("/bookworm/home")

    assert response.status_code == 302
    assert "/bookworm/login" in response.headers["Location"]


def test_home_with_session(logged_in_client):

    response = logged_in_client.get("/bookworm/home")

    assert response.status_code == 200


def test_mybooks_requires_login(client):

    response = client.get("/api/mybooks")

    assert response.status_code == 401
    assert response.get_json()["error"] == "Login required"


def test_login_success(client, mock_cursor):

    mock_cursor.fetchone.return_value = {
        "user_id": 1,
        "username": "testuser",
        "password_hash": generate_password_hash("Bookworm@123")
    }

    response = client.post("/bookworm/login", data={
        "input_value": "testuser",
        "password": "Bookworm@123"
    })

    assert response.status_code == 302
    assert "/bookworm/home" in response.headers["Location"]

    with client.session_transaction() as sess:
        assert sess["user_id"] == 1
        assert sess["username"] == "testuser"


def test_login_wrong_password(client, mock_cursor):

    mock_cursor.fetchone.return_value = {
        "user_id": 1,
        "username": "testuser",
        "password_hash": generate_password_hash("Bookworm@123")
    }

    response = client.post("/bookworm/login", data={
        "input_value": "testuser",
        "password": "Incorrect@123"
    })

    assert response.status_code == 302
    assert "/bookworm/login" in response.headers["Location"]

    with client.session_transaction() as sess:
        assert "user_id" not in sess


def test_login_unknown_user(client, mock_cursor):

    mock_cursor.fetchone.return_value = None

    response = client.post("/bookworm/login", data={
        "input_value": "unknownuser",
        "password": "Bookworm@123"
    })

    assert response.status_code == 302
    assert "/bookworm/login" in response.headers["Location"]

    with client.session_transaction() as sess:
        assert "user_id" not in sess


def test_logout(logged_in_client):

    response = logged_in_client.get("/bookworm/logout")

    assert response.status_code == 302

    with logged_in_client.session_transaction() as sess:
        assert "user_id" not in sess
        assert "username" not in sess


def test_home_after_logout(logged_in_client):

    logged_in_client.get("/bookworm/logout")

    response = logged_in_client.get("/bookworm/home")

    assert response.status_code == 302
    assert "/bookworm/login" in response.headers["Location"]