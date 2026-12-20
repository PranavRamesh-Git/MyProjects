import pytest


def test_get_mybooks(logged_in_client, mock_cursor):

    fake_books = [
        {
            "book_id": 1,
            "google_book_id": "abc123",
            "title": "Dune",
            "reading_status": "FINISHED"
        },
        {
            "book_id": 2,
            "google_book_id": "xyz456",
            "title": "Gone Girl",
            "reading_status": "CURRENTLY READING"
        }
    ]

    mock_cursor.fetchall.return_value = fake_books

    response = logged_in_client.get("/api/mybooks")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] is True
    assert len(data["mybooks"]) == 2

    actual_ids = {
        book["google_book_id"]
        for book in data["mybooks"]
    }

    assert actual_ids == {"abc123", "xyz456"}


def test_empty_mybooks(logged_in_client, mock_cursor):

    mock_cursor.fetchall.return_value = []

    response = logged_in_client.get("/api/mybooks")

    assert response.status_code == 200
    assert response.get_json()["status"] is False


def test_add_book_without_login(client):

    response = client.post(
        "/api/discover/addtoMybooks",
        json={
            "google_book_id": "abc123",
            "title": "Dune"
        }
    )

    assert response.status_code == 401


def test_add_book_invalid_json(logged_in_client):

    response = logged_in_client.post(
        "/api/discover/addtoMybooks",
        data="invalid json",
        content_type="application/json"
    )

    assert response.status_code == 400


@pytest.mark.parametrize("payload", [
    {},
    {"title": "Dune"},
    {"google_book_id": "abc123"},
    {"google_book_id": 123, "title": "Dune"},
    {"google_book_id": "abc123", "title": ""},
    {"google_book_id": "abc123", "title": 100},
    {
        "google_book_id": "abc123",
        "title": "Dune",
        "summary": 123
    }
])
def test_invalid_book_data(logged_in_client,mock_cursor,payload):

    response = logged_in_client.post("/api/discover/addtoMybooks",json=payload)

    assert response.status_code == 400

    mock_cursor.execute.assert_not_called()


def test_add_book_success(logged_in_client, mock_cursor):

    mock_cursor.fetchone.return_value = {
        "book_id": 10
    }

    response = logged_in_client.post(
        "/api/discover/addtoMybooks",
        json={
            "google_book_id": "abc123",
            "title": "Dune",
            "summary": "Science fiction",
            "image_url": "/static/images/NA.png"
        }
    )

    assert response.status_code == 200

    assert response.get_json()["message"] == (
        "Book successfully added to My Books"
    )

    # INSERT book, SELECT ID, INSERT user-book record.
    assert mock_cursor.execute.call_count == 3


def test_remove_book_success(logged_in_client, mock_cursor):

    mock_cursor.fetchone.return_value = {
        "book_id": 1,
        "google_book_id": "abc123",
        "user_id": 1
    }

    response = logged_in_client.post(
        "/api/mybooks/remove",
        json={"google_book_id": "abc123"}
    )

    assert response.status_code == 200
    assert "success" in response.get_json()


def test_change_reading_status(logged_in_client,mock_cursor):

    mock_cursor.fetchone.return_value = {
        "reading_status": "ON MY BOOKS"
    }

    response = logged_in_client.patch(
        "/api/mybooks/status_change",
        json={
            "google_book_id": "abc123",
            "reading_status": "ON MY BOOKS",
            "new_status": "FINISHED"
        }
    )

    assert response.status_code == 200
    assert "success" in response.get_json()