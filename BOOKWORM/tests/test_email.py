from unittest.mock import patch
from email_utils import send_reset_email

import pytest
import smtplib


def test_send_reset_email(monkeypatch):

    monkeypatch.setenv("SMTP_HOST", "smtp.example.com")
    monkeypatch.setenv("SMTP_PORT", "465")
    monkeypatch.setenv("SMTP_USERNAME", "testuser")
    monkeypatch.setenv("SMTP_PASSWORD", "test-password")
    monkeypatch.setenv("MAIL_FROM", "books@example.com")

    reset_link = (
        "http://localhost/reset-password/test-token"
    )

    with patch("email_utils.smtplib.SMTP_SSL") as mock_smtp:

        send_reset_email(
            "reader@example.com",
            reset_link
        )

        smtp = mock_smtp.return_value.__enter__.return_value

        smtp.login.assert_called_once_with(
            "testuser",
            "test-password"
        )

        smtp.send_message.assert_called_once()

        message = smtp.send_message.call_args.args[0]

        assert message["To"] == "reader@example.com"
        assert message["From"] == "books@example.com"

        assert message["Subject"] == (
            "BOOKWORM - RESET PASSWORD"
        )

        assert reset_link in message.get_content()


#Simulate an SMTP failure
def test_email_connection_failure(monkeypatch):

    monkeypatch.setenv("SMTP_HOST", "smtp.example.com")
    monkeypatch.setenv("SMTP_PORT", "465")
    monkeypatch.setenv("MAIL_FROM", "books@example.com")

    with patch("email_utils.smtplib.SMTP_SSL") as mock_smtp:

        mock_smtp.side_effect = smtplib.SMTPException(
            "Connection failed"
        )

        with pytest.raises(smtplib.SMTPException):

            send_reset_email(
                "reader@example.com",
                "http://localhost/reset-password/test-token"
            )