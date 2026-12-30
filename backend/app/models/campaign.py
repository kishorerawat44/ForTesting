from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import String, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Campaign(Base):
    """A batch of outreach: uploaded contacts, research, drafts and sends."""

    __tablename__ = "campaigns"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[str | None] = mapped_column(Text, default=None)

    # Phase 4+ campaign-level generation inputs
    objective: Mapped[str | None] = mapped_column(Text, default=None)
    target_industry: Mapped[str | None] = mapped_column(String(255), default=None)
    selected_services: Mapped[str | None] = mapped_column(Text, default=None)  # comma list
    email_tone: Mapped[str | None] = mapped_column(String(50), default=None)
    additional_instructions: Mapped[str | None] = mapped_column(Text, default=None)
    desired_length: Mapped[str | None] = mapped_column(String(50), default=None)

    # draft | active | paused | archived
    status: Mapped[str] = mapped_column(String(50), default="draft", index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    contacts: Mapped[list["Contact"]] = relationship(  # noqa: F821
        back_populates="campaign", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"<Campaign {self.id}: {self.name} ({self.status})>"
