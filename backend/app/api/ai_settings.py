"""AI connection API: guided LM Studio setup (test connection, models, test prompt, save)."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.services import ai_client

router = APIRouter(prefix="/ai", tags=["ai"])


class AITestRequest(BaseModel):
    base_url: str = Field(default="http://localhost:1234/v1")
    api_key: str = "lm-studio"


class AIPromptRequest(AITestRequest):
    model: str


class AISaveRequest(BaseModel):
    base_url: str | None = None
    api_key: str | None = None
    model: str | None = None


@router.get("/status")
def ai_status(db: Session = Depends(get_db)) -> dict:
    """Current effective config + live probe of LM Studio."""
    config = ai_client.get_ai_config(db)
    probe = ai_client.probe_connection(config.base_url, config.api_key)
    return {
        "base_url": config.base_url,
        "api_key_set": bool(config.api_key),
        "model": config.model or None,
        "probe": probe.to_dict(),
    }


@router.post("/test-connection")
def ai_test_connection(payload: AITestRequest) -> dict:
    probe = ai_client.probe_connection(payload.base_url, payload.api_key)
    return probe.to_dict()


@router.post("/test-prompt")
def ai_test_prompt(payload: AIPromptRequest) -> dict:
    result = ai_client.test_prompt(payload.base_url, payload.model, payload.api_key)
    return result.to_dict()


@router.put("/settings")
def ai_save_settings(payload: AISaveRequest, db: Session = Depends(get_db)) -> dict:
    config = ai_client.save_ai_config(
        db,
        base_url=payload.base_url,
        api_key=payload.api_key,
        model=payload.model,
    )
    probe = ai_client.probe_connection(config.base_url, config.api_key)
    return {
        "base_url": config.base_url,
        "api_key_set": bool(config.api_key),
        "model": config.model or None,
        "probe": probe.to_dict(),
    }
