from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import ORMModel


class CampaignCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    objective: str | None = None
    target_industry: str | None = None
    selected_services: list[str] | None = None
    email_tone: str | None = None
    additional_instructions: str | None = None
    desired_length: str | None = None


class CampaignUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    objective: str | None = None
    target_industry: str | None = None
    selected_services: list[str] | None = None
    email_tone: str | None = None
    additional_instructions: str | None = None
    desired_length: str | None = None
    status: str | None = None


class CampaignResponse(ORMModel):
    id: int
    name: str
    description: str | None = None
    objective: str | None = None
    target_industry: str | None = None
    selected_services: list[str] | None = None
    email_tone: str | None = None
    status: str
    created_at: datetime
    updated_at: datetime | None = None
    contact_count: int = 0
    stats: dict[str, int] = {}


class CampaignStatusUpdate(BaseModel):
    status: str = Field(pattern="^(draft|active|paused|archived)$")
