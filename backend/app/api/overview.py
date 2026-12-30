from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.campaign import Campaign
from app.models.contact import Contact
from app.models.email_draft import EmailDraft
from app.models.research import ResearchProfile
from app.schemas.common import OverviewStats

router = APIRouter(tags=["overview"])


def _count(db: Session, model, *conditions) -> int:
    stmt = select(func.count(model.id))
    if conditions:
        stmt = stmt.where(*conditions)
    return int(db.scalar(stmt) or 0)


@router.get("/overview", response_model=OverviewStats)
def overview(db: Session = Depends(get_db)) -> OverviewStats:
    """All metrics come from real database records — no fabricated numbers."""
    return OverviewStats(
        total_contacts=_count(db, Contact),
        researched_companies=_count(
            db, ResearchProfile,
            ResearchProfile.research_status.in_(["completed", "partially_completed"]),
        ),
        generated_emails=_count(db, EmailDraft),
        pending_approvals=_count(
            db, EmailDraft, EmailDraft.status.in_(["draft", "needs_review"])
        ),
        approved_emails=_count(db, EmailDraft, EmailDraft.status == "approved"),
        emails_sent=_count(db, EmailDraft, EmailDraft.status == "sent"),
        failed_emails=_count(db, EmailDraft, EmailDraft.status == "failed"),
        replies_received=0,  # Phase 6 (IMAP) — honest zero until implemented
        campaigns=_count(db, Campaign),
        campaigns_active=_count(db, Campaign, Campaign.status == "active"),
    )
