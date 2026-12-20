from unittest.mock import patch
from app import fetch_google_books
from caching import cache


def test_google_books_cache(redis_cache_app):

    search = "pytest-dune"
    orderby = "relevance"

    # Remove any previous cached result for this search.
    cache.delete_memoized(
        fetch_google_books,
        search,
        orderby
    )

    try:

        with patch("app.google_session.get") as mock_get:

            fake_data = {
                "items": [
                    {
                        "id": "test123",
                        "volumeInfo": {
                            "title": "Dune"
                        }
                    }
                ]
            }

            mock_get.return_value.json.return_value = fake_data

            # First call: cache miss
            result1 = fetch_google_books(search, orderby)

            # Second call: cache hit
            result2 = fetch_google_books(search, orderby)

            assert result1 == fake_data
            assert result2 == fake_data

            # Google Books should only be called once.
            mock_get.assert_called_once()

    finally:

        # Clean up the test cache entry.
        cache.delete_memoized(
            fetch_google_books,
            search,
            orderby
        )