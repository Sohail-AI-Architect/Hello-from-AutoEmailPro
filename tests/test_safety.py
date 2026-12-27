from unittest.mock import patch

import pytest
import main


def test_delivery(monkeypatch):
    monkeypatch.setenv("SENDER_EMAIL", "sender@example.invalid")
    monkeypatch.setenv("SENDER_PASSWORD", "test-only")
    monkeypatch.setenv("SMTP_PORT", "587")
    with patch("main.smtplib.SMTP") as client, patch("main.datetime") as clock:
        clock.now.return_value.strftime.return_value = "Monday"
        main.send_email("Sample", "test@example.invalid")
        smtp = client.return_value.__enter__.return_value
        smtp.starttls.assert_called_once()
        msg = smtp.send_message.call_args.args[0]
        assert msg["To"] == "test@example.invalid"
        assert "Monday" in msg["Subject"]


def test_reject_invalid_address(monkeypatch):
    monkeypatch.setenv("SENDER_EMAIL", "sender@example.invalid")
    monkeypatch.setenv("SENDER_PASSWORD", "test-only")
    with pytest.raises(ValueError):
        main.send_email("Sample", "invalid")
