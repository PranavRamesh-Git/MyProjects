import pytest
from app import validate_password


def test_valid_password():
    assert validate_password("Bookworm@123") is None


def test_short_password():
    assert validate_password("Ab1!") is not None


def test_password_without_uppercase():
    assert validate_password("bookworm@123") is not None


def test_password_without_lowercase():
    assert validate_password("BOOKWORM@123") is not None


def test_password_without_number():
    assert validate_password("Bookworm@") is not None


def test_password_without_special_character():
    assert validate_password("Bookworm123") is not None


def test_empty_password():
    assert validate_password("") is not None


def test_minimum_password_length():
    assert validate_password("Abcde1@2") is None


@pytest.mark.parametrize("password", [
    "",
    "abc",
    "password123",
    "PASSWORD123",
    "Password123",
    "Password@"
])
def test_invalid_passwords(password):

    assert validate_password(password) is not None