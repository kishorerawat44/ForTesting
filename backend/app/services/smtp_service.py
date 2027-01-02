"""SMTP (Hostinger) connection service with plain-English diagnostics.

Manual testing tools:
  * probe_smtp()      — connect, STARTTLS, authenticate; diagnose every failure
  * send_test_email() — send a test message (or simulate it in test mode)
  * pause/resume      — global sending kill switch

Credentials: the password is stored in the OS credential store (keyring /
Windows Credential Manager) when available, with a local-database fallback.
It is never returned by any API endpoint.
"""
from __future__ import annotations

import smtplib
import socket
import ssl
import time
from dataclasses import dataclass, field
from email.message import EmailMessage
from email.utils import formataddr
from typing import Any

DEFAULT_HOST = "smtp.hostinger.com"
DEFAULT_PORT = 587

KEY_HOST = "smtp.host"
KEY_PORT = "smtp.port"
KEY_STARTTLS = "smtp.use_starttls"
KEY_USERNAME = "smtp.username"
KEY_SENDER_NAME = "smtp.sender_name"
KEY_SENDER_EMAIL = "smtp.sender_email"
KEY_DAILY_LIMIT = "smtp.daily_limit"
KEY_INTERVAL = "smtp.interval_seconds"
KEY_TEST_MODE = "smtp.test_mode"
KEY_PAUSED = "smtp.sending_paused"
KEY_PASSWORD_FALLBACK = "smtp.password_fallback"  # only when keyring is unavailable

KEYRING_SERVICE = "jn_mailpilot_smtp"


@dataclass
class SmtpConfig:
    host: str = DEFAULT_HOST
    port: int = DEFAULT_PORT
    use_starttls: bool = True
    username: str = ""
    sender_name: str = ""
    sender_email: str = ""
    daily_limit: int = 50
    interval_seconds: int = 30
    test_mode: bool = True
    paused: bool = False

    def public_dict(self) -> dict[str, Any]:
        """Safe representation — never includes the password."""
        return {
            "host": self.host,
            "port": self.port,
            "use_starttls": self.use_starttls,
            "username": self.username,
            "sender_name": self.sender_name,
            "sender_email": self.sender_email,
            "daily_limit": self.daily_limit,
            "interval_seconds": self.interval_seconds,
            "test_mode": self.test_mode,
            "paused": self.paused,
        }


@dataclass
class SmtpProbe:
    ok: bool = False
    connected: bool = False
    tls: bool = False
    authenticated: bool = False
    error: str | None = None
    diagnosis: str | None = None
    hints: list[str] = field(default_factory=list)
    elapsed_ms: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "connected": self.connected,
            "tls": self.tls,
            "authenticated": self.authenticated,
            "error": self.error,
            "diagnosis": self.diagnosis,
            "hints": self.hints,
            "elapsed_ms": self.elapsed_ms,
        }


@dataclass
class SmtpSendResult:
    ok: bool = False
    simulated: bool = False
    to: str | None = None
    error: str | None = None
    diagnosis: str | None = None
    hints: list[str] = field(default_factory=list)
    elapsed_ms: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "simulated": self.simulated,
            "to": self.to,
            "error": self.error,
            "diagnosis": self.diagnosis,
            "hints": self.hints,
            "elapsed_ms": self.elapsed_ms,
        }


# ---------------------------------------------------------------------------
# Settings persistence (DB overrides env defaults)
# ---------------------------------------------------------------------------


def get_smtp_config(db) -> SmtpConfig:
    from app.config import settings
    from app.models.settings_entry import SettingsEntry

    def _get(key: str) -> Any:
        entry = db.query(SettingsEntry).filter(SettingsEntry.key == key).first()
        return None if entry is None else entry.value

    host = _get(KEY_HOST) or settings.smtp_host or DEFAULT_HOST
    port = _get(KEY_PORT)
    starttls = _get(KEY_STARTTLS)
    username = _get(KEY_USERNAME) or settings.smtp_username or ""
    sender_name = _get(KEY_SENDER_NAME) or settings.smtp_sender_name or ""
    sender_email = _get(KEY_SENDER_EMAIL) or settings.smtp_sender_email or ""
    daily_limit = _get(KEY_DAILY_LIMIT)
    interval = _get(KEY_INTERVAL)
    test_mode = _get(KEY_TEST_MODE)
    paused = _get(KEY_PAUSED)

    return SmtpConfig(
        host=str(host),
        port=int(port) if port is not None else int(settings.smtp_port or DEFAULT_PORT),
        use_starttls=bool(starttls) if starttls is not None else bool(settings.smtp_use_starttls),
        username=str(username),
        sender_name=str(sender_name),
        sender_email=str(sender_email),
        daily_limit=int(daily_limit) if daily_limit is not None else int(settings.smtp_daily_limit),
        interval_seconds=int(interval) if interval is not None else int(settings.smtp_interval_seconds),
        test_mode=bool(test_mode) if test_mode is not None else bool(settings.smtp_test_mode),
        paused=bool(paused) if paused is not None else False,
    )


def _set_setting(db, key: str, value: Any) -> None:
    from app.models.settings_entry import SettingsEntry

    entry = db.query(SettingsEntry).filter(SettingsEntry.key == key).first()
    if entry is None:
        db.add(SettingsEntry(key=key, value=value))
    else:
        entry.value = value


def save_smtp_config(
    db,
    *,
    host: str | None = None,
    port: int | None = None,
    use_starttls: bool | None = None,
    username: str | None = None,
    password: str | None = None,
    sender_name: str | None = None,
    sender_email: str | None = None,
    daily_limit: int | None = None,
    interval_seconds: int | None = None,
    test_mode: bool | None = None,
) -> SmtpConfig:
    if host is not None:
        _set_setting(db, KEY_HOST, host.strip() or DEFAULT_HOST)
    if port is not None:
        _set_setting(db, KEY_PORT, int(port))
    if use_starttls is not None:
        _set_setting(db, KEY_STARTTLS, bool(use_starttls))
    if username is not None:
        _set_setting(db, KEY_USERNAME, username.strip() or None)
    if sender_name is not None:
        _set_setting(db, KEY_SENDER_NAME, sender_name.strip() or None)
    if sender_email is not None:
        _set_setting(db, KEY_SENDER_EMAIL, sender_email.strip() or None)
    if daily_limit is not None:
        _set_setting(db, KEY_DAILY_LIMIT, int(daily_limit))
    if interval_seconds is not None:
        _set_setting(db, KEY_INTERVAL, int(interval_seconds))
    if test_mode is not None:
        _set_setting(db, KEY_TEST_MODE, bool(test_mode))
    if password is not None and password != "":
        store_password(db, password, username=username)
    db.commit()
    return get_smtp_config(db)


def set_paused(db, paused: bool) -> SmtpConfig:
    _set_setting(db, KEY_PAUSED, bool(paused))
    db.commit()
    return get_smtp_config(db)


# ---------------------------------------------------------------------------
# Password storage (keyring first, DB fallback)
# ---------------------------------------------------------------------------


def store_password(db, password: str, username: str = "") -> str:
    """Store the SMTP password. Returns 'keyring' or 'local_db'."""
    account = username or "default"
    try:
        import keyring

        keyring.set_password(KEYRING_SERVICE, account, password)
        return "keyring"
    except Exception:
        _set_setting(db, KEY_PASSWORD_FALLBACK, password)
        return "local_db"


def get_password(db, username: str = "") -> str | None:
    account = username or "default"
    try:
        import keyring

        stored = keyring.get_password(KEYRING_SERVICE, account)
        if stored:
            return stored
    except Exception:
        pass
    from app.models.settings_entry import SettingsEntry

    entry = db.query(SettingsEntry).filter(SettingsEntry.key == KEY_PASSWORD_FALLBACK).first()
    return None if entry is None or entry.value is None else str(entry.value)


def password_is_set(db, username: str = "") -> bool:
    return bool(get_password(db, username))


# ---------------------------------------------------------------------------
# Diagnostics
# ---------------------------------------------------------------------------

_HOST_HINTS = [
    "Hostinger's SMTP host is smtp.hostinger.com — check for typos.",
    "No spaces, and no http:// in the host field.",
]

_PORT_HINTS = [
    "Use port 587 with STARTTLS (recommended).",
    "Port 465 uses implicit SSL and is not supported by this form — switch to 587.",
]

_TIMEOUT_HINTS = [
    "Check your internet connection.",
    "Some networks/firewalls block outbound SMTP ports — try another network.",
]

_AUTH_HINTS = [
    "Username must be your FULL mailbox email address (e.g. hello@yourdomain.com).",
    "The password is your mailbox password — some providers require an app password.",
]

_TLS_HINTS = [
    "Use port 587 with STARTTLS enabled.",
    "If your provider only offers port 465 (implicit SSL), that mode is not supported yet — use 587.",
]


def _diagnose_exception(exc: Exception, config_host: str, config_port: int) -> tuple[str, str, list[str]]:
    """Map an exception to (error_code, diagnosis, hints)."""
    if isinstance(exc, socket.gaierror):
        return (
            "host_not_found",
            f"Could not find the SMTP server '{config_host}'.",
            _HOST_HINTS,
        )
    if isinstance(exc, ConnectionRefusedError):
        return (
            "connection_refused",
            f"The SMTP server refused the connection on port {config_port}.",
            _PORT_HINTS,
        )
    if isinstance(exc, (socket.timeout, TimeoutError)):
        return ("timeout", "The SMTP server did not respond in time.", _TIMEOUT_HINTS)
    if isinstance(exc, smtplib.SMTPAuthenticationError):
        return (
            "auth_failed",
            "The SMTP server rejected the username or password.",
            _AUTH_HINTS,
        )
    if isinstance(exc, smtplib.SMTPNotSupportedError):
        return (
            "starttls_unsupported",
            "This server/port does not support STARTTLS.",
            _TLS_HINTS,
        )
    if isinstance(exc, ssl.SSLError):
        return (
            "tls_failed",
            "The secure (TLS) connection to the SMTP server failed.",
            _TLS_HINTS,
        )
    if isinstance(exc, smtplib.SMTPRecipientsRefused):
        return (
            "recipient_refused",
            "The SMTP server refused the recipient address.",
            ["Check the recipient email address is complete and correct."],
        )
    if isinstance(exc, smtplib.SMTPServerDisconnected):
        return (
            "server_disconnected",
            "The SMTP server closed the connection unexpectedly.",
            ["Retry in a moment.", "Confirm the port (587) and STARTTLS setting."],
        )
    if isinstance(exc, smtplib.SMTPResponseException):
        code = getattr(exc, "smtp_code", "?")
        msg = getattr(exc, "smtp_error", b"")
        text = msg.decode(errors="ignore") if isinstance(msg, bytes) else str(msg)
        return (
            f"smtp_error_{code}",
            f"The SMTP server returned an error ({code}): {text}",
            ["Check host, port and credentials.", "Retry in a moment — temporary server errors happen."],
        )
    return ("unknown", f"SMTP error: {exc}", ["Check host, port and credentials."])


# ---------------------------------------------------------------------------
# Probes and test sending
# ---------------------------------------------------------------------------


def probe_smtp(
    host: str,
    port: int,
    use_starttls: bool,
    username: str = "",
    password: str | None = None,
    timeout: float = 8.0,
) -> SmtpProbe:
    """Connect → EHLO → STARTTLS (optional) → login (if credentials given)."""
    result = SmtpProbe()
    t0 = time.monotonic()

    if not host.strip():
        result.error = "no_host"
        result.diagnosis = "No SMTP host configured."
        result.hints = _HOST_HINTS
        return result
    if not port:
        result.error = "no_port"
        result.diagnosis = "No SMTP port configured."
        result.hints = _PORT_HINTS
        return result

    server: smtplib.SMTP | None = None
    try:
        server = smtplib.SMTP(host.strip(), int(port), timeout=timeout)
        result.connected = True
        server.ehlo()
        if use_starttls:
            context = ssl.create_default_context()
            server.starttls(context=context)
            server.ehlo()
            result.tls = True
        if username and password:
            server.login(username, password)
            result.authenticated = True
        result.ok = True
    except Exception as exc:  # noqa: BLE001 — every failure must become a diagnosis
        code, diagnosis, hints = _diagnose_exception(exc, host.strip(), int(port))
        result.error = code
        result.diagnosis = diagnosis
        result.hints = hints
    finally:
        if server is not None:
            try:
                server.quit()
            except Exception:
                try:
                    server.close()
                except Exception:
                    pass
        result.elapsed_ms = int((time.monotonic() - t0) * 1000)

    if result.ok and not (username and password):
        result.diagnosis = (
            "Connection works. No username/password saved yet — authentication was not tested."
        )
        result.hints = ["Add the full mailbox email as username and its password to test the login."]
    return result


def send_test_email(
    config: SmtpConfig,
    password: str | None,
    to_email: str,
    timeout: float = 15.0,
) -> SmtpSendResult:
    """Send a test email — or simulate it when test mode is on."""
    from email_validator import EmailNotValidError, validate_email

    result = SmtpSendResult(to=to_email.strip() if to_email else None)

    to_clean = (to_email or "").strip()
    if not to_clean:
        result.error = "no_recipient"
        result.diagnosis = "Enter a recipient email address for the test."
        return result
    try:
        validate_email(to_clean, check_deliverability=False)
    except EmailNotValidError:
        result.error = "invalid_recipient"
        result.diagnosis = f"'{to_clean}' is not a valid email address."
        result.hints = ["Use a full address like you@example.com."]
        return result
    if not config.sender_email:
        result.error = "no_sender_email"
        result.diagnosis = "No sender email configured."
        result.hints = ["Set the sender email (the mailbox you send from) and save."]
        return result

    # Test mode: never actually send.
    if config.test_mode:
        result.ok = True
        result.simulated = True
        result.elapsed_ms = 1
        return result

    t0 = time.monotonic()
    server: smtplib.SMTP | None = None
    try:
        msg = EmailMessage()
        msg["Subject"] = "JN MailPilot — test email"
        msg["From"] = formataddr((config.sender_name or "", config.sender_email))
        msg["To"] = to_clean
        msg.set_content(
            "This is a test email from JN MailPilot.\n\n"
            "If you received it, your SMTP settings work — sending a campaign will use the same path."
        )

        server = smtplib.SMTP(config.host.strip(), int(config.port), timeout=timeout)
        server.ehlo()
        if config.use_starttls:
            server.starttls(context=ssl.create_default_context())
            server.ehlo()
        if config.username and password:
            server.login(config.username, password)
        server.send_message(msg)
        result.ok = True
    except Exception as exc:  # noqa: BLE001
        code, diagnosis, hints = _diagnose_exception(exc, config.host.strip(), int(config.port))
        result.error = code
        result.diagnosis = diagnosis
        result.hints = hints
    finally:
        if server is not None:
            try:
                server.quit()
            except Exception:
                try:
                    server.close()
                except Exception:
                    pass
        result.elapsed_ms = int((time.monotonic() - t0) * 1000)
    return result
