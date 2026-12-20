def test_users_only_see_their_own_books(
    client,
    test_db,
    create_user
):

    user_a = create_user(
        "user_a",
        "a@example.com",
        "1111111111"
    )

    user_b = create_user(
        "user_b",
        "b@example.com",
        "2222222222"
    )

    # Login as User A
    with client.session_transaction() as sess:
        sess["user_id"] = user_a

    response = client.post(
        "/api/discover/addtoMybooks",
        json={
            "google_book_id": "book-a",
            "title": "Dune"
        }
    )

    assert response.status_code == 200

    # Login as User B
    with client.session_transaction() as sess:
        sess["user_id"] = user_b

    response = client.post(
        "/api/discover/addtoMybooks",
        json={
            "google_book_id": "book-b",
            "title": "Gone Girl"
        }
    )

    assert response.status_code == 200

    # Switch back to User A
    with client.session_transaction() as sess:
        sess["user_id"] = user_a

    response = client.get("/api/mybooks")

    assert response.status_code == 200

    ids = {
        book["google_book_id"]
        for book in response.get_json()["mybooks"]
    }

    assert ids == {"book-a"}
    assert "book-b" not in ids

#Attempt to delete another user's book
def test_cannot_remove_another_users_book(
    client,
    test_db,
    create_user
):

    owner = create_user(
        "owner",
        "owner@example.com",
        "1111111111"
    )

    other_user = create_user(
        "other",
        "other@example.com",
        "2222222222"
    )

    # Owner saves a book.
    with client.session_transaction() as sess:
        sess["user_id"] = owner

    response = client.post(
        "/api/discover/addtoMybooks",
        json={
            "google_book_id": "owner-book",
            "title": "Dune"
        }
    )

    assert response.status_code == 200

    # Another user attempts to remove it.
    with client.session_transaction() as sess:
        sess["user_id"] = other_user

    response = client.post(
        "/api/mybooks/remove",
        json={"google_book_id": "owner-book"}
    )

    # The improved API should return 404.
    assert response.status_code == 404

    # Confirm the owner's record still exists.
    with client.session_transaction() as sess:
        sess["user_id"] = owner

    response = client.get("/api/mybooks")

    ids = [
        book["google_book_id"]
        for book in response.get_json()["mybooks"]
    ]

    assert "owner-book" in ids