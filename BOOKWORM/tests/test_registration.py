from werkzeug.security import check_password_hash


def test_registration_missing_fields(client, mock_cursor):

    response = client.post("/bookworm/register", data={
        "username": "testuser"
    })

    assert response.status_code == 302
    assert "/bookworm/register" in response.headers["Location"]

    mock_cursor.execute.assert_not_called()


def test_registration_invalid_password(client, mock_cursor):

    response = client.post("/bookworm/register", data={
        "fullname": "Test User",
        "username": "testuser",
        "email": "test@example.com",
        "phone": "9999999999",
        "password": "abc"
    })

    assert response.status_code == 302
    assert "/bookworm/register" in response.headers["Location"]

    mock_cursor.execute.assert_not_called()


def test_registration_duplicate_user(client, mock_cursor):

    mock_cursor.fetchone.return_value = {
        "user_id": 1,
        "username": "testuser"
    }

    response = client.post("/bookworm/register", data={
        "fullname": "Test User",
        "username": "testuser",
        "email": "test@example.com",
        "phone": "9999999999",
        "password": "Bookworm@123"
    })

    assert response.status_code == 302
    assert "/bookworm/register" in response.headers["Location"]

    # Only the existing-user SELECT should execute.
    assert mock_cursor.execute.call_count == 1


def test_registration_success(client, mock_cursor):

    mock_cursor.fetchone.return_value = None

    response = client.post("/bookworm/register", data={
        "fullname": "Test User",
        "username": "testuser",
        "email": "test@example.com",
        "phone": "9999999999",
        "password": "Bookworm@123"
    })

    assert response.status_code == 302
    assert "/bookworm/login" in response.headers["Location"]

    assert mock_cursor.execute.call_count == 2

    # Retrieve arguments from the INSERT statement.
    insert_call = mock_cursor.execute.call_args_list[1]

    sql = insert_call.args[0]
    parameters = insert_call.args[1]

    assert "INSERT INTO users" in sql

    stored_password_hash = parameters[1]

    assert stored_password_hash != "Bookworm@123"

    assert check_password_hash(
        stored_password_hash,
        "Bookworm@123"
    )