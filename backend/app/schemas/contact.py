from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ORMModel


class ContactResponse(ORMModel):
    id: int
    campaign_id: int
    source_row: int
    company_name: str | None = None
    email: str | None = None
    website: str | None = None
    industry: str | None = None
    contact_person: str | None = None
    country: str | None = None
    additional_info: str | None = None
    email_valid: bool = False
    issues: list[str] | None = None
    is_duplicate_email: bool = False
    is_duplicate_company: bool = False
    is_selected: bool = True
    created_at: datetime
    research_status: str | None = None


class ContactUpdate(BaseModel):
    company_name: str | None = None
    email: str | None = None
    website: str | None = None
    industry: str | None = None
    contact_person: str | None = None
    country: str | None = None
    additional_info: str | None = None
    is_selected: bool | None = None


class ContactCreate(BaseModel):
    """Manual contact entry (no Excel needed)."""

    company_name: str | None = None
    email: str | None = None
    website: str | None = None
    industry: str | None = None
    contact_person: str | None = None
    country: str | None = None
    additional_info: str | None = None


class ContactSelectionUpdate(BaseModel):
    contact_ids: list[int]
    is_selected: bool
