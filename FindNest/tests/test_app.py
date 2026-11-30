import uuid

from db import get_db_connection
from werkzeug.security import check_password_hash

#testing login page
def test_login_page(client):

    response = client.get("/")

    assert response.status_code == 200

    assert b"Login" in response.data

#access dashboard without auth
def test_dashboard_without_login(client):

    response = client.get("/dashboard")

    assert response.status_code == 302

    assert response.headers["Location"] == "/"

#registering user and verify db records 



def test_create_user(client):

    username = f"test_{uuid.uuid4().hex[:8]}"

    try:

        response = client.post(
            "/create",
            data={
                "fullname": "Test User",
                "username": username,
                "email": f"{username}@example.com",
                "password": "TestPassword123!",
                "account_number": username,
                "contact_number": "9000000000"
            }
        )

        assert response.status_code == 302

        with get_db_connection() as connection:

            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    SELECT id, username, password_hash
                    FROM users
                    WHERE username = %s
                    """,
                    (username,)
                )

                user = cursor.fetchone()

                assert user is not None

                assert user["username"] == username

                assert check_password_hash(
                    user["password_hash"],
                    "TestPassword123!"
                )

                cursor.execute(
                    """
                    SELECT user_id FROM user_profiles
                    WHERE user_id = %s
                    """,
                    (user["id"],)
                )

                assert cursor.fetchone() is not None

    finally:

        with get_db_connection() as connection:

            with connection.cursor() as cursor:

                cursor.execute(
                    "DELETE FROM users WHERE username = %s",
                    (username,)
                )

                connection.commit()

#Successful login

def test_successful_login(client):

    response = client.post(
        "/",
        data={
            "username": "pytest_user",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 302 # succesful redirect


    with client.session_transaction() as session:

        assert "user_id" in session

        assert session["username"] == "pytest_user"

        assert session["role"] == "USER"

    with get_db_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT last_login FROM users
                WHERE username = %s
                """,
                ("pytest_user",)
            )

            user = cursor.fetchone()

            assert user["last_login"] is not None

#test incorrect password

def test_invalid_password(client):

    response = client.post(
        "/",
        data={
            "username": "pytest_user",
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 302

    assert response.headers["Location"] == "/"

    with client.session_transaction() as session:

        assert "user_id" not in session

#test login with follows redirect 
def test_successful_login(client):

    response = client.post(
        "/",
        data={
            "username": "pytest_user",
            "password": "TestPassword123!"
        },
        follow_redirects=True
    )

    assert response.status_code == 200