"""SMTP settings API: manual test tools for Hostinger SMTP."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.services import smtp_service

router = APIRouter(prefix="/smtp", tags=["smtp"])


class SmtpProbeRequest(BaseModel):
    host: str = "smtp.hostinger.com"
    port: int = Field(default=587, ge=1, le=65535)
    use_starttls: bool = True
    username: str = ""
    password: str | None = None  # optional: reuse saved password when omitted


class SmtpSaveRequest(BaseModel):
    host: str | None = None
    port: int | None = Field(default=None, ge=1, le=65535)
    use_starttls: bool | None = None
    username: str | None = None
    password: str | None = None
    sender_name: str | None = None
    sender_email: str | None = None
    daily_limit: int | None = Field(default=None, ge=1, le=10000)
    interval_seconds: int | None = Field(default=None, ge=0, le=86400)
    test_mode: bool | None = None


class SmtpTestEmailRequest(BaseModel):
    to_email: str = Field(min_length=3)


class PauseRequest(BaseModel):
    paused: bool


def _status_payload(db: Session) -> dict:
    config = smtp_service.get_smtp_config(db)
    return {
        **config.public_dict(),
        "password_set": smtp_service.password_is_set(db, config.username),
    }


@router.get("/status")
def smtp_status(db: Session = Depends(get_db)) -> dict:
    return _status_payload(db)


@router.post("/test-connection")
def smtp_test_connection(payload: SmtpProbeRequest, db: Session = Depends(get_db)) -> dict:
    password = payload.password
    if password is None and payload.username:
        password = smtp_service.get_password(db, payload.username)
    probe = smtp_service.probe_smtp(
        payload.host,
        payload.port,
        payload.use_starttls,
        payload.username,
        password,
    )
    return probe.to_dict()


@router.put("/settings")
def smtp_save_settings(payload: SmtpSaveRequest, db: Session = Depends(get_db)) -> dict:
    config = smtp_service.save_smtp_config(
        db,
        host=payload.host,
        port=payload.port,
        use_starttls=payload.use_starttls,
        username=payload.username,
        password=payload.password,
        sender_name=payload.sender_name,
        sender_email=payload.sender_email,
        daily_limit=payload.daily_limit,
        interval_seconds=payload.interval_seconds,
        test_mode=payload.test_mode,
    )
    return _status_payload(db)


@router.post("/test-email")
def smtp_test_email(payload: SmtpTestEmailRequest, db: Session = Depends(get_db)) -> dict:
    """Send a test email (simulated when test mode is ON)."""
    config = smtp_service.get_smtp_config(db)
    password = smtp_service.get_password(db, config.username)
    result = smtp_service.send_test_email(config, password, payload.to_email)
    return result.to_dict()


@router.post("/pause")
def smtp_pause(payload: PauseRequest, db: Session = Depends(get_db)) -> dict:
    """Global kill switch: pause/resume all sending."""
    smtp_service.set_paused(db, payload.paused)
    return _status_payload(db)
