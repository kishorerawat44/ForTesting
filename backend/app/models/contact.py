from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import String, Text, DateTime, ForeignKey, Boolean, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Contact(Base):
    """One row imported from an uploaded spreadsheet."""

    __tablename__ = "contacts"

    id: Mapped[int] = mapped_column(primary_key=True)
    campaign_id: Mapped[int] = mapped_column(
        ForeignKey("campaigns.id", ondelete="CASCADE"), index=True
    )

    # Original spreadsheet row number (1-based, header row excluded) — never renumbered.
    source_row: Mapped[int] = mapped_column(Integer)

    company_name: Mapped[str | None] = mapped_column(String(255), default=None, index=True)
    email: Mapped[str | None] = mapped_column(String(320), default=None, index=True)
    website: Mapped[str | None] = mapped_column(String(500), default=None)
    industry: Mapped[str | None] = mapped_column(String(255), default=None)
    contact_person: Mapped[str | None] = mapped_column(String(255), default=None)
    country: Mapped[str | None] = mapped_column(String(255), default=None)
    additional_info: Mapped[str | None] = mapped_column(Text, default=None)

    # Import diagnostics
    email_valid: Mapped[bool] = mapped_column(Boolean, default=False)
    issues: Mapped[str | None] = mapped_column(Text, default=None)  # JSON list of issue codes
    is_duplicate_email: Mapped[bool] = mapped_column(Boolean, default=False)
    is_duplicate_company: Mapped[bool] = mapped_column(Boolean, default=False)
    is_selected: Mapped[bool] = mapped_column(Boolean, default=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    campaign: Mapped["Campaign"] = relationship(back_populates="contacts")  # noqa: F821
    research: Mapped["ResearchProfile | None"] = relationship(  # noqa: F821
        back_populates="contact", uselist=False, cascade="all, delete-orphan"
    )
    drafts: Mapped[list["EmailDraft"]] = relationship(  # noqa: F821
        back_populates="contact", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Contact {self.id}: {self.company_name} <{self.email}> row={self.source_row}>"
