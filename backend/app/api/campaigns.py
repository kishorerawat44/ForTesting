from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.campaign import Campaign
from app.models.contact import Contact
from app.models.email_draft import EmailDraft
from app.schemas.campaign import (
    CampaignCreate,
    CampaignResponse,
    CampaignStatusUpdate,
    CampaignUpdate,
)

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


def _to_response(db: Session, campaign: Campaign) -> CampaignResponse:
    contact_count = int(
        db.scalar(
            select(func.count(Contact.id)).where(Contact.campaign_id == campaign.id)
        )
        or 0
    )
    drafts = db.scalars(
        select(EmailDraft).where(EmailDraft.campaign_id == campaign.id)
    ).all()
    by_status: dict[str, int] = {}
    for d in drafts:
        by_status[d.status] = by_status.get(d.status, 0) + 1
    services = None
    if campaign.selected_services:
        services = [s.strip() for s in campaign.selected_services.split(",") if s.strip()]
    return CampaignResponse(
        id=campaign.id,
        name=campaign.name,
        description=campaign.description,
        objective=campaign.objective,
        target_industry=campaign.target_industry,
        selected_services=services,
        email_tone=campaign.email_tone,
        status=campaign.status,
        created_at=campaign.created_at,
        updated_at=campaign.updated_at,
        contact_count=contact_count,
        stats={
            "contacts": contact_count,
            "drafts": len(drafts),
            **{f"drafts_{k}": v for k, v in by_status.items()},
        },
    )


def _get_or_404(db: Session, campaign_id: int) -> Campaign:
    campaign = db.get(Campaign, campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found.")
    return campaign


@router.get("", response_model=list[CampaignResponse])
def list_campaigns(db: Session = Depends(get_db)):
    campaigns = db.scalars(select(Campaign).order_by(Campaign.created_at.desc())).all()
    return [_to_response(db, c) for c in campaigns]


@router.post("", response_model=CampaignResponse, status_code=201)
def create_campaign(payload: CampaignCreate, db: Session = Depends(get_db)):
    campaign = Campaign(
        name=payload.name,
        description=payload.description,
        objective=payload.objective,
        target_industry=payload.target_industry,
        selected_services=",".join(payload.selected_services) if payload.selected_services else None,
        email_tone=payload.email_tone,
        additional_instructions=payload.additional_instructions,
        desired_length=payload.desired_length,
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return _to_response(db, campaign)


@router.get("/{campaign_id}", response_model=CampaignResponse)
def get_campaign(campaign_id: int, db: Session = Depends(get_db)):
    return _to_response(db, _get_or_404(db, campaign_id))


@router.patch("/{campaign_id}", response_model=CampaignResponse)
def update_campaign(campaign_id: int, payload: CampaignUpdate, db: Session = Depends(get_db)):
    campaign = _get_or_404(db, campaign_id)
    data = payload.model_dump(exclude_unset=True)
    if "selected_services" in data:
        services = data.pop("selected_services")
        campaign.selected_services = ",".join(services) if services else None
    for key, value in data.items():
        setattr(campaign, key, value)
    db.commit()
    db.refresh(campaign)
    return _to_response(db, campaign)


@router.post("/{campaign_id}/status", response_model=CampaignResponse)
def set_campaign_status(campaign_id: int, payload: CampaignStatusUpdate, db: Session = Depends(get_db)):
    campaign = _get_or_404(db, campaign_id)
    campaign.status = payload.status
    db.commit()
    db.refresh(campaign)
    return _to_response(db, campaign)


@router.delete("/{campaign_id}", status_code=204)
def delete_campaign(campaign_id: int, db: Session = Depends(get_db)):
    campaign = _get_or_404(db, campaign_id)
    db.delete(campaign)
    db.commit()
    return None
