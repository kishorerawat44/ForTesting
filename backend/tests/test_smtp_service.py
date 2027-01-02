"""SMTP service tests: diagnostics, test-mode sends, settings, kill switch."""
from __future__ import annotations

import smtplib
import socket

from app.services import smtp_service


# ---------------------------------------------------------------------------
# Diagnostics
# ---------------------------------------------------------------------------


def test_probe_empty_host():
    result = smtp_service.probe_smtp("", 587, True)
    assert result.ok is False
    assert result.error == "no_host"
    assert result.diagnosis
    assert result.hints


def test_probe_empty_port():
    result = smtp_service.probe_smtp("smtp.hostinger.com", 0, True)
    assert result.ok is False
    assert result.error == "no_port"


def test_probe_connection_refused_localhost():
    # Port 9 (discard) is closed in the sandbox -> immediate connection refused.
    result = smtp_service.probe_smtp("127.0.0.1", 9, False, timeout=2)
    assert result.ok is False
    assert result.connected is False
    assert result.error in ("connection_refused", "timeout", "server_disconnected")
    assert result.diagnosis
    assert result.hints


def test_diagnose_host_not_found():
    code, diagnosis, hints = smtp_service._diagnose_exception(
        socket.gaierror("name or service not known"), "bad.host.invalid", 587
    )
    assert code == "host_not_found"
    assert "bad.host.invalid" in diagnosis
    assert hints


def test_diagnose_auth_failed():
    exc = smtplib.SMTPAuthenticationError(535, b"authentication failed")
    code, diagnosis, hints = smtp_service._diagnose_exception(exc, "smtp.hostinger.com", 587)
    assert code == "auth_failed"
    assert "username or password" in diagnosis.lower()
    assert hints


def test_diagnose_starttls_unsupported():
    code, diagnosis, _ = smtp_service._diagnose_exception(
        smtplib.SMTPNotSupportedError("STARTTLS not supported"), "smtp.example.com", 25
    )
    assert code == "starttls_unsupported"
    assert "STARTTLS" in diagnosis


def test_diagnose_timeout():
    code, diagnosis, hints = smtp_service._diagnose_exception(TimeoutError("timed out"), "smtp.hostinger.com", 587)
    assert code == "timeout"
    assert "respond" in diagnosis
    assert hints


# ---------------------------------------------------------------------------
# Test email
# ---------------------------------------------------------------------------


def _config(**overrides):
    defaults = dict(
        host="smtp.hostinger.com",
        port=587,
        use_starttls=True,
        username="hello@example.com",
        sender_name="Jasoda Nandan Studio",
        sender_email="hello@example.com",
        test_mode=True,
    )
    defaults.update(overrides)
    return smtp_service.SmtpConfig(**defaults)


def test_test_email_simulated_in_test_mode():
    result = smtp_service.send_test_email(_config(test_mode=True), "pw", "someone@example.com")
    assert result.ok is True
    assert result.simulated is True
    assert result.to == "someone@example.com"


def test_test_email_invalid_recipient():
    result = smtp_service.send_test_email(_config(test_mode=True), "pw", "not-an-email")
    assert result.ok is False
    assert result.error == "invalid_recipient"
    assert result.diagnosis


def test_test_email_no_recipient():
    result = smtp_service.send_test_email(_config(test_mode=True), "pw", "")
    assert result.ok is False
    assert result.error == "no_recipient"


def test_test_email_no_sender():
    result = smtp_service.send_test_email(_config(test_mode=True, sender_email=""), "pw", "a@b.example")
    assert result.ok is False
    assert result.error == "no_sender_email"


# ---------------------------------------------------------------------------
# API round-trips
# ---------------------------------------------------------------------------


def test_smtp_status_defaults(client):
    resp = client.get("/api/smtp/status")
    assert resp.status_code == 200
    body = resp.json()
    assert body["host"] == "smtp.hostinger.com"
    assert body["port"] == 587
    assert body["test_mode"] is True
    assert body["password_set"] is False
    assert "password" not in body  # password never leaves the backend


def test_smtp_save_settings_and_password(client):
    resp = client.put(
        "/api/smtp/settings",
        json={
            "host": "smtp.hostinger.com",
            "port": 587,
            "username": "hello@example.com",
            "password": "secret-password",
            "sender_name": "Jasoda Nandan Studio",
            "sender_email": "hello@example.com",
            "daily_limit": 25,
            "interval_seconds": 45,
            "test_mode": True,
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["username"] == "hello@example.com"
    assert body["daily_limit"] == 25
    assert body["interval_seconds"] == 45
    assert body["password_set"] is True
    assert "secret-password" not in resp.text


def test_smtp_test_email_endpoint_simulated(client):
    client.put(
        "/api/smtp/settings",
        json={"username": "hello@example.com", "password": "pw", "sender_email": "hello@example.com", "test_mode": True},
    )
    resp = client.post("/api/smtp/test-email", json={"to_email": "someone@example.com"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["ok"] is True
    assert body["simulated"] is True


def test_smtp_pause_resume_kill_switch(client):
    paused = client.post("/api/smtp/pause", json={"paused": True}).json()
    assert paused["paused"] is True
    resumed = client.post("/api/smtp/pause", json={"paused": False}).json()
    assert resumed["paused"] is False


def test_smtp_test_connection_endpoint_bad_host(client):
    resp = client.post(
        "/api/smtp/test-connection",
        json={"host": "127.0.0.1", "port": 9, "use_starttls": False, "username": ""},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["ok"] is False
    assert body["diagnosis"]
