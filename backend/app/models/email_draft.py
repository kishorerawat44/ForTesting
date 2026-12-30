from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import String, Text, DateTime, ForeignKey, Integer, JSON, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class EmailDraft(Base):
    """A generated outreach email.

    Approval is enforced by content hashing: ``approved_hash`` stores the hash of
    the content at approval time. Sending requires status == 'approved' AND
    ``hash(content) == approved_hash``. Editing the content clears the approval.
    """

    __tablename__ = "email_drafts"

    id: Mapped[int] = mapped_column(primary_key=True)
    contact_id: Mapped[int] = mapped_column(
        ForeignKey("contacts.id", ondelete="CASCADE"), index=True
    )
    campaign_id: Mapped[int] = mapped_column(
        ForeignKey("campaigns.id", ondelete="CASCADE"), index=True
    )

    subject: Mapped[str | None] = mapped_column(Text, default=None)
    body_text: Mapped[str | None] = mapped_column(Text, default=None)
    body_html: Mapped[str | None] = mapped_column(Text, default=None)
    services: Mapped[list | None] = mapped_column(JSON, default=None)
    personalisation_explanation: Mapped[str | None] = mapped_column(Text, default=None)
    research_refs: Mapped[list | None] = mapped_column(JSON, default=None)

    quality_score: Mapped[int | None] = mapped_column(Integer, default=None)
    quality_notes: Mapped[str | None] = mapped_column(Text, default=None)
    quality_passed: Mapped[bool | None] = mapped_column(Boolean, default=None)

    # draft | needs_review | approved | rejected | queued | sending | sent | failed | cancelled
    status: Mapped[str] = mapped_column(String(50), default="draft", index=True)

    content_hash: Mapped[str | None] = mapped_column(String(64), default=None)
    approved_hash: Mapped[str | None] = mapped_column(String(64), default=None)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    approved_by: Mapped[str | None] = mapped_column(String(255), default=None)

    is_edited: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    contact: Mapped["Contact"] = relationship(back_populates="drafts")  # noqa: F821
    campaign: Mapped["Campaign"] = relationship()  # noqa: F821
    send_logs: Mapped[list["SendLog"]] = relationship(  # noqa: F821
        back_populates="draft", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<EmailDraft {self.id} [{self.status}] contact={self.contact_id}>"
