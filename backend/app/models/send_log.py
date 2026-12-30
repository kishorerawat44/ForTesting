from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import String, Text, DateTime, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class SendLog(Base):
    """One delivery attempt (or simulated attempt) for an email draft."""

    __tablename__ = "send_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    draft_id: Mapped[int] = mapped_column(
        ForeignKey("email_drafts.id", ondelete="CASCADE"), index=True
    )

    attempt: Mapped[int] = mapped_column(Integer, default=1)
    # queued | sending | sent | simulated_sent | failed_permanent | failed_temporary | cancelled
    status: Mapped[str] = mapped_column(String(50), default="queued")
    detail: Mapped[str | None] = mapped_column(Text, default=None)
    simulated: Mapped[bool] = mapped_column(default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    draft: Mapped["EmailDraft"] = relationship(back_populates="send_logs")  # noqa: F821
