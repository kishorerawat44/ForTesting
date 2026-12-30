from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import String, Text, DateTime, ForeignKey, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ResearchProfile(Base):
    """Research + business-analysis result for a single contact."""

    __tablename__ = "research_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    contact_id: Mapped[int] = mapped_column(
        ForeignKey("contacts.id", ondelete="CASCADE"), unique=True, index=True
    )

    company_name: Mapped[str | None] = mapped_column(String(255), default=None)
    website: Mapped[str | None] = mapped_column(String(500), default=None)
    industry: Mapped[str | None] = mapped_column(String(255), default=None)
    business_description: Mapped[str | None] = mapped_column(Text, default=None)
    products_services: Mapped[str | None] = mapped_column(Text, default=None)
    findings: Mapped[str | None] = mapped_column(Text, default=None)
    opportunities: Mapped[str | None] = mapped_column(Text, default=None)

    # JSON list of service names
    recommended_services: Mapped[list | None] = mapped_column(JSON, default=None)
    relevance_score: Mapped[int | None] = mapped_column(Integer, default=None)
    relevance_reasoning: Mapped[str | None] = mapped_column(Text, default=None)
    first_service: Mapped[str | None] = mapped_column(String(100), default=None)

    # JSON list of {title, url, accessed_at}
    sources: Mapped[list | None] = mapped_column(JSON, default=None)

    # pending | in_progress | completed | partially_completed | failed | needs_review
    research_status: Mapped[str] = mapped_column(
        String(50), default="pending", index=True
    )
    error_message: Mapped[str | None] = mapped_column(Text, default=None)
    researched_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), default=None
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    contact: Mapped["Contact"] = relationship(back_populates="research")  # noqa: F821

    def __repr__(self) -> str:  # pragma: no cover
        return f"<ResearchProfile {self.id}: {self.company_name} [{self.research_status}]>"
