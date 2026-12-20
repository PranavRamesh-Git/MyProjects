from unittest.mock import patch
from werkzeug.security import generate_password_hash

def test_login_success(client):

    fake_user = {
        "user_id": 1,
        "username": "testuser",
        "password_hash": generate_password_hash("Bookworm@123")
    }

    with patch("app.get_db_connection") as mock_db:

        mock_cursor = (
            mock_db.return_value
            .__enter__.return_value
            .cursor.return_value
            .__enter__.return_value
        )

        mock_cursor.fetchone.return_value = fake_user

        response = client.post("/bookworm/login", data={
            "input_value": "testuser",
            "password": "Bookworm@123"
        })

    assert response.status_code == 302
    assert "/bookworm/home" in response.headers["Location"]

    with client.session_transaction() as sess:
        assert sess["user_id"] == 1