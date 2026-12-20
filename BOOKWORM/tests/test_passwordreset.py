from app import generate_reset_token
from app import hash_reset_token


def test_token_generated():

    token = generate_reset_token()

    assert isinstance(token, str)
    assert len(token) > 0


def test_tokens_are_different():

    token1 = generate_reset_token()
    token2 = generate_reset_token()

    assert token1 != token2


def test_token_hash_is_deterministic():

    token = "example-token"

    assert hash_reset_token(token) == hash_reset_token(token)


def test_token_hash_is_not_raw_token():

    token = generate_reset_token()

    hashed_token = hash_reset_token(token)

    assert hashed_token != token
    assert len(hashed_token) == 64


#Test password recovery with an unknown email
from unittest.mock import patch


def test_forgot_unknown_email(client, mock_cursor):

    mock_cursor.fetchone.return_value = None

    with patch("app.send_reset_email") as mock_email:

        response = client.post("/forgot", data={
            "email": "unknown@example.com"
        })

        mock_email.assert_not_called()

    assert response.status_code == 302
    assert "/forgot" in response.headers["Location"]

#Test password recovery with a registered email
def test_forgot_registered_email(client, mock_cursor):

    mock_cursor.fetchone.return_value = {
        "user_id": 1,
        "email": "reader@example.com"
    }

    with patch("app.send_reset_email") as mock_email:

        response = client.post("/forgot", data={
            "email": "reader@example.com"
        })

        mock_email.assert_called_once()

        arguments = mock_email.call_args.args

        assert arguments[0] == "reader@example.com"
        assert "/reset-password/" in arguments[1]

    assert response.status_code == 302

#Test an expired or nonexistent reset token
def test_invalid_reset_token(client, mock_cursor):

    mock_cursor.fetchone.return_value = None

    response = client.get(
        "/reset-password/invalid-token"
    )

    assert response.status_code == 302
    assert "/forgot" in response.headers["Location"]