"""AI playground API: manual chat + structured JSON testing against LM Studio."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.services import ai_client

router = APIRouter(prefix="/ai", tags=["ai"])


class ChatMessage(BaseModel):
    role: str = Field(pattern="^(system|user|assistant)$")
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    model: str | None = None
    base_url: str | None = None
    api_key: str | None = None
    temperature: float = Field(default=0.7, ge=0, le=2)
    max_tokens: int | None = Field(default=None, ge=1, le=8192)


class StructuredTestRequest(BaseModel):
    prompt: str = Field(min_length=1)
    schema_hint: str = Field(
        default='{"company_name": string, "industry": string, "summary": string}'
    )
    model: str | None = None
    base_url: str | None = None
    api_key: str | None = None


@router.post("/chat")
def ai_chat(payload: ChatRequest, db: Session = Depends(get_db)) -> dict:
    """Manual playground chat: run any messages through the configured model."""
    config = ai_client.get_ai_config(db)
    model = payload.model or config.model
    if not model:
        return {
            "ok": False,
            "content": None,
            "model": None,
            "error": "no_model_selected",
            "diagnosis": "No model is selected. Open AI Settings, test the connection and pick a model.",
            "hints": ["Go to AI Settings → Test connection → choose a model → Save settings."],
            "elapsed_ms": None,
        }
    result = ai_client.chat(
        payload.base_url or config.base_url,
        model,
        [m.model_dump() for m in payload.messages],
        api_key=payload.api_key if payload.api_key is not None else config.api_key,
        temperature=payload.temperature,
        max_tokens=payload.max_tokens,
    )
    return result.to_dict()


@router.post("/test-structured")
def ai_test_structured(payload: StructuredTestRequest, db: Session = Depends(get_db)) -> dict:
    """Check whether the selected model can reliably produce valid JSON."""
    config = ai_client.get_ai_config(db)
    model = payload.model or config.model
    if not model:
        return {
            "ok": False,
            "parsed": None,
            "raw": None,
            "model": None,
            "error": "no_model_selected",
            "diagnosis": "No model is selected. Open AI Settings, test the connection and pick a model.",
            "hints": ["Go to AI Settings → Test connection → choose a model → Save settings."],
            "elapsed_ms": None,
        }
    return ai_client.chat_json(
        payload.base_url or config.base_url,
        model,
        payload.prompt,
        payload.schema_hint,
        api_key=payload.api_key if payload.api_key is not None else config.api_key,
    )
