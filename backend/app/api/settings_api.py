from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import config_warnings, settings
from app.database import get_db
from app.models.settings_entry import SettingsEntry

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("")
def list_settings(db: Session = Depends(get_db)) -> dict:
    entries = db.scalars(select(SettingsEntry)).all()
    stored = {e.key: e.value for e in entries}
    return {
        "stored": stored,
        "effective": {
            "lm_studio_base_url": settings.lm_studio_base_url,
            "lm_studio_model": settings.lm_studio_model,
            "smtp_host": settings.smtp_host,
            "smtp_port": settings.smtp_port,
            "smtp_test_mode": settings.smtp_test_mode,
            "smtp_sender_name": settings.smtp_sender_name,
            "smtp_sender_email": settings.smtp_sender_email,
        },
        "warnings": config_warnings(),
    }
