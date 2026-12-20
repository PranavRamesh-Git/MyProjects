from unittest.mock import patch
import requests
import pytest


def test_discover_requires_login(client):

    response = client.get("/api/discover")

    assert response.status_code == 401


def test_discover_empty_search(logged_in_client):

    with patch("app.fetch_google_books") as mock_fetch:

        response = logged_in_client.get("/api/discover")

        mock_fetch.assert_not_called()

    assert response.status_code == 200

    data = response.get_json()

    assert data["all_books"] == []
    assert data["mybooks"] == []


def test_discover_success(logged_in_client, mock_cursor):

    fake_google_data = {
        "items": [
            {
                "id": "test-book-001",
                "volumeInfo": {
                    "title": "Dune",
                    "authors": ["Frank Herbert"],
                    "description": "Science fiction",
                    "publishedDate": "1965"
                }
            }
        ]
    }

    mock_cursor.fetchall.return_value = []

    with patch("app.fetch_google_books") as mock_fetch:

        mock_fetch.return_value = fake_google_data

        response = logged_in_client.get(
            "/api/discover",
            query_string={"search": "Dune"}
        )

        mock_fetch.assert_called_once_with(
            "Dune",
            "relevance"
        )

    assert response.status_code == 200

    books = response.get_json()["all_books"]

    assert len(books) == 1

    assert books[0]["google_book_id"] == "test-book-001"
    assert books[0]["title"] == "Dune"
    assert books[0]["authors"] == ["Frank Herbert"]
    assert books[0]["shelfStatus"] is False


def test_discover_saved_book(logged_in_client, mock_cursor):

    mock_cursor.fetchall.return_value = [
        {
            "google_book_id": "test-book-001",
            "reading_status": "FINISHED"
        }
    ]

    with patch("app.fetch_google_books") as mock_fetch:

        mock_fetch.return_value = {
            "items": [
                {
                    "id": "test-book-001",
                    "volumeInfo": {"title": "Dune"}
                }
            ]
        }

        response = logged_in_client.get(
            "/api/discover",
            query_string={"search": "Dune"}
        )

    assert response.status_code == 200

    book = response.get_json()["all_books"][0]

    assert book["shelfStatus"] is True


def test_discover_no_results(logged_in_client, mock_cursor):

    mock_cursor.fetchall.return_value = []

    with patch("app.fetch_google_books") as mock_fetch:

        mock_fetch.return_value = {}

        response = logged_in_client.get(
            "/api/discover",
            query_string={"search": "unknown-book"}
        )

    assert response.status_code == 200
    assert response.get_json()["all_books"] == []


def test_discover_invalid_sort(logged_in_client, mock_cursor):

    mock_cursor.fetchall.return_value = []

    with patch("app.fetch_google_books") as mock_fetch:

        mock_fetch.return_value = {"items": []}

        response = logged_in_client.get(
            "/api/discover",
            query_string={
                "search": "Dune",
                "orderby": "invalid-sort"
            }
        )

        mock_fetch.assert_called_once_with(
            "Dune",
            "relevance"
        )

    assert response.status_code == 200


@pytest.mark.parametrize("exception", [
    requests.exceptions.HTTPError("503 Service Unavailable"),
    requests.exceptions.Timeout("Request timed out"),
    requests.exceptions.ConnectionError("Connection failed"),
    ValueError("Invalid JSON")
])
def test_discover_api_failures(
    logged_in_client,
    exception
):

    with patch("app.fetch_google_books") as mock_fetch:

        mock_fetch.side_effect = exception

        response = logged_in_client.get(
            "/api/discover",
            query_string={"search": "Dune"}
        )

    assert response.status_code == 502

    assert response.get_json()["error"] == (
        "Google Books is temporarily unavailable"
    )
