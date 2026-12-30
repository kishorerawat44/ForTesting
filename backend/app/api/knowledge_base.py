from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from app.config import settings

router = APIRouter(prefix="/knowledge-base", tags=["knowledge-base"])


class KnowledgeBasePayload(BaseModel):
    content: str


@router.get("")
def read_knowledge_base() -> dict:
    path = settings.knowledge_base_path
    content = path.read_text(encoding="utf-8") if path.exists() else ""
    return {"path": str(path), "content": content}


@router.put("")
def write_knowledge_base(payload: KnowledgeBasePayload) -> dict:
    path = settings.knowledge_base_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(payload.content, encoding="utf-8")
    return {"path": str(path), "bytes": len(payload.content.encode("utf-8"))}
