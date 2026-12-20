import pytest
from unittest.mock import patch
from app import app as flask_app
import os
import psycopg
from psycopg.rows import dict_row
from werkzeug.security import generate_password_hash
from flask import Flask
from caching import cache
from rate_limiting import limiter

@pytest.fixture
def client(monkeypatch):

    monkeypatch.setitem(
        flask_app.config,
        "TESTING",
        True
    )

    monkeypatch.setitem(
        flask_app.config,
        "WTF_CSRF_ENABLED",
        False
    )

    monkeypatch.setattr(
        limiter,
        "enabled",
        False
    )

    with flask_app.test_client() as test_client:
        yield test_client

@pytest.fixture
def logged_in_client(client):

    with client.session_transaction() as sess:
        sess["user_id"] = 1
        sess["username"] = "testuser"

    return client


@pytest.fixture
def mock_cursor():

    with patch("app.get_db_connection") as mock_db:

        fake_connection = mock_db.return_value.__enter__.return_value
        
        cursor = fake_connection.cursor.return_value.__enter__.return_value
        
        yield cursor


@pytest.fixture
def test_db(monkeypatch):

    def connect():

        connection = psycopg.connect(
            os.environ["TEST_DATABASE_URL"],
            row_factory=dict_row
        )

        with connection.cursor() as cursor:

            cursor.execute("SELECT current_database()")

            name = cursor.fetchone()["current_database"]

        if name != "bookworm_test":
            connection.close()
            raise RuntimeError("Unsafe test database")

        return connection

    monkeypatch.setattr("app.get_db_connection", connect)

    def cleanup():

        with connect() as connection:
            with connection.cursor() as cursor:

                cursor.execute("""
                    TRUNCATE TABLE users, books
                    RESTART IDENTITY CASCADE
                """)

    cleanup()

    try:
        yield connect
    finally:
        cleanup()


@pytest.fixture
def create_user(test_db):

    def create(username, email, phone):

        with test_db() as connection:
            with connection.cursor() as cursor:

                cursor.execute("""
                    INSERT INTO users (
                        username,
                        fullname,
                        email,
                        phone,
                        password_hash
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING user_id
                """, (
                    username,
                    username,
                    email,
                    phone,
                    generate_password_hash("Bookworm@123")
                ))

                return cursor.fetchone()["user_id"]

    return create



@pytest.fixture
def redis_cache_app():

    test_app = Flask(__name__)

    test_app.config.update(
        TESTING=True,
        CACHE_TYPE="RedisCache",
        CACHE_REDIS_URL=os.environ["TEST_CACHE_REDIS_URL"],
        CACHE_DEFAULT_TIMEOUT=600,
        CACHE_KEY_PREFIX="bookworm:test:"
    )

    cache.init_app(test_app)

    with test_app.app_context():
        yield test_app