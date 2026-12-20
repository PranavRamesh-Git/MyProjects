from flask import Flask
from flask_caching import Cache
from unittest.mock import Mock


def test_cache_hit():

    app = Flask(__name__)

    app.config["CACHE_TYPE"] = "SimpleCache"

    cache = Cache(app)

    external_api = Mock(return_value={"title": "Dune"})

    @cache.memoize(timeout=600)
    def fetch_book(book_id):

        return external_api(book_id)

    with app.app_context():

        result1 = fetch_book("123")
        result2 = fetch_book("123")

    assert result1 == result2

    external_api.assert_called_once_with("123")


def test_different_cache_keys():

    app = Flask(__name__)

    app.config["CACHE_TYPE"] = "SimpleCache"

    cache = Cache(app)

    external_api = Mock(
        side_effect=lambda book: {"title": book}
    )

    @cache.memoize(timeout=600)
    def fetch_book(title):

        return external_api(title)

    with app.app_context():

        result1 = fetch_book("Dune")
        result2 = fetch_book("Gone Girl")

    assert result1["title"] == "Dune"
    assert result2["title"] == "Gone Girl"

    assert external_api.call_count == 2


def test_cache_invalidation():

    app = Flask(__name__)

    app.config["CACHE_TYPE"] = "SimpleCache"

    cache = Cache(app)

    external_api = Mock(return_value={"title": "Dune"})

    @cache.memoize(timeout=600)
    def fetch_book(book_id):

        return external_api(book_id)

    with app.app_context():

        fetch_book("123")
        fetch_book("123")

        assert external_api.call_count == 1

        cache.delete_memoized(fetch_book, "123")

        fetch_book("123")

        assert external_api.call_count == 2