"""Application configuration.

Reads settings from environment variables (see .env.example at the repo root).
Nothing here is a secret by default: SMTP passwords live in the OS credential
store, not in environment variables.
"""
from __future__ import annotations

import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Repository root (backend/app/config.py -> ../../..)
REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = REPO_ROOT / "backend"
DATA_DIR = REPO_ROOT / "data"
KNOWLEDGE_BASE_PATH = REPO_ROOT / "knowledge_base" / "jasoda_nandan_knowledge.md"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- Server ---
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000
    frontend_port: int = 5173

    # --- Database ---
    database_url: str = f"sqlite:///{(DATA_DIR / 'jn_mailpilot.db').as_posix()}"

    # --- LM Studio (local AI) ---
    lm_studio_base_url: str = "http://localhost:1234/v1"
    lm_studio_api_key: str = "lm-studio"
    lm_studio_model: str = ""  # empty -> auto-detect from /v1/models
    ai_request_timeout: int = 120
    ai_max_retries: int = 2

    # --- Research ---
    research_timeout: int = 20
    research_delay_seconds: float = 1.0
    research_max_pages: int = 5

    # --- SMTP (Hostinger) ---
    smtp_host: str = "smtp.hostinger.com"
    smtp_port: int = 587
    smtp_use_starttls: bool = True
    smtp_username: str = ""
    smtp_sender_name: str = "Jasoda Nandan Studio"
    smtp_sender_email: str = ""
    smtp_daily_limit: int = 50
    smtp_interval_seconds: int = 30
    smtp_test_mode: bool = True  # True = simulated delivery, never sends real email

    # --- IMAP (reply detection, Phase 6) ---
    imap_host: str = ""
    imap_port: int = 993
    imap_username: str = ""
    imap_use_ssl: bool = True

    # --- Security ---
    max_upload_mb: int = 10

    # --- Knowledge base ---
    knowledge_base_path: Path = KNOWLEDGE_BASE_PATH

    @property
    def database_path(self) -> Path:
        """Absolute path to the SQLite file."""
        if self.database_url.startswith("sqlite:///"):
            raw = self.database_url[len("sqlite:///"):]
            if raw.startswith("/"):
                return Path(raw)
            # Relative sqlite path is relative to the backend working dir.
            return (BACKEND_DIR / raw).resolve()
        return DATA_DIR / "jn_mailpilot.db"


settings = Settings()


def ensure_runtime_dirs() -> None:
    """Create data/upload directories if missing."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "uploads").mkdir(parents=True, exist_ok=True)


def env_file_present() -> bool:
    return (REPO_ROOT / ".env").exists() or (BACKEND_DIR / ".env").exists()


def config_warnings() -> list[str]:
    """Non-fatal configuration issues worth surfacing to the user."""
    warnings: list[str] = []
    if not env_file_present():
        warnings.append(
            "No .env file found. Using built-in defaults; copy .env.example to .env "
            "to configure LM Studio / SMTP."
        )
    if settings.smtp_test_mode:
        warnings.append("SMTP test mode is ON: no real emails will be sent.")
    if settings.lm_studio_model:
        warnings.append(f"LM Studio model is pinned to '{settings.lm_studio_model}'.")
    return warnings
