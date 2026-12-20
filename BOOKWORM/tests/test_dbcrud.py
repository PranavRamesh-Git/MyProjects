def test_add_book_persists(
    client,
    test_db,
    create_user
):

    user_id = create_user(
        "testuser",
        "test@example.com",
        "9999999999"
    )

    with client.session_transaction() as sess:
        sess["user_id"] = user_id

    response = client.post(
        "/api/discover/addtoMybooks",
        json={
            "google_book_id": "test-book-01",
            "title": "Dune"
        }
    )

    assert response.status_code == 200

    with test_db() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT b.title, ub.reading_status
                FROM user_books ub
                JOIN books b ON ub.book_id = b.book_id
                WHERE ub.user_id = %s
                  AND b.google_book_id = %s
            """, (user_id, "test-book-01"))

            result = cursor.fetchone()

    assert result is not None
    assert result["title"] == "Dune"
    assert result["reading_status"] == "ON MY BOOKS"


def test_duplicate_book_not_created(
    client,
    test_db,
    create_user
):

    user_id = create_user(
        "testuser",
        "test@example.com",
        "9999999999"
    )

    with client.session_transaction() as sess:
        sess["user_id"] = user_id

    payload = {
        "google_book_id": "test-book-01",
        "title": "Dune"
    }

    for _ in range(2):

        response = client.post(
            "/api/discover/addtoMybooks",
            json=payload
        )

        assert response.status_code == 200

    with test_db() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT COUNT(*) AS count
                FROM user_books ub
                JOIN books b ON ub.book_id = b.book_id
                WHERE ub.user_id = %s
                  AND b.google_book_id = %s
            """, (user_id, "test-book-01"))

            count = cursor.fetchone()["count"]

    assert count == 1


def test_book_lifecycle(client, test_db, create_user):

    user_id = create_user(
        "reader",
        "reader@example.com",
        "8888888888"
    )

    with client.session_transaction() as sess:
        sess["user_id"] = user_id

    # CREATE
    response = client.post(
        "/api/discover/addtoMybooks",
        json={
            "google_book_id": "book-001",
            "title": "Gone Girl"
        }
    )

    assert response.status_code == 200

    # READ
    response = client.get("/api/mybooks")

    assert response.status_code == 200
    assert len(response.get_json()["mybooks"]) == 1

    # UPDATE
    response = client.patch(
        "/api/mybooks/status_change",
        json={
            "google_book_id": "book-001",
            "reading_status": "ON MY BOOKS",
            "new_status": "FINISHED"
        }
    )

    assert response.status_code == 200

    response = client.get("/api/mybooks")

    book = response.get_json()["mybooks"][0]

    assert book["reading_status"] == "FINISHED"

    # DELETE
    response = client.post(
        "/api/mybooks/remove",
        json={"google_book_id": "book-001"}
    )

    assert response.status_code == 200

    # VERIFY deletion
    response = client.get("/api/mybooks")

    assert response.get_json()["status"] is False