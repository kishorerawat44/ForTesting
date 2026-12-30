from __future__ import annotations

from datetime import datetime
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class ORMModel(BaseModel):
    """Base schema that can be built from an ORM instance."""

    model_config = ConfigDict(from_attributes=True)


class HealthResponse(BaseModel):
    status: str
    version: str
    database: str
    warnings: list[str] = []


class OverviewStats(BaseModel):
    total_contacts: int = 0
    researched_companies: int = 0
    generated_emails: int = 0
    pending_approvals: int = 0
    approved_emails: int = 0
    emails_sent: int = 0
    failed_emails: int = 0
    replies_received: int = 0
    campaigns: int = 0
    campaigns_active: int = 0


class ImportIssue(BaseModel):
    """A single problem found on an imported row."""

    row: int
    code: str
    message: str


class ImportPreview(ORMModel):
    """Result of parsing a spreadsheet before committing contacts."""

    filename: str
    sheet_name: str | None = None
    headers: list[str] = []
    header_row: int | None = None
    suggested_mapping: dict[str, str | None] = {}
    rows: list[dict[str, Any]] = []
    total_rows: int = 0
    valid_rows: int = 0
    empty_rows: int = 0
    duplicate_email_rows: list[int] = []
    duplicate_company_rows: list[int] = []
    missing_website_rows: list[int] = []
    invalid_email_rows: list[int] = []
    issues: list[ImportIssue] = []
    statistics: dict[str, int] = {}


class ImportConfirmRequest(BaseModel):
    campaign_id: int
    filename: str  # preview token returned by /imports/preview
    mapping: dict[str, str | None]
    selected_rows: list[int] | None = None  # None -> import all non-empty rows
    skip_duplicates: bool = True


class ImportReport(BaseModel):
    campaign_id: int
    imported: int = 0
    skipped_empty: int = 0
    skipped_invalid_email: int = 0
    skipped_duplicate_email: int = 0
    skipped_duplicate_company: int = 0
    skipped_unselected: int = 0
    contacts: list[int] = []
    issues: list[ImportIssue] = []
