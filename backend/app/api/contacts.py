from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.campaign import Campaign
from app.models.contact import Contact
from app.schemas.contact import (
    ContactCreate,
    ContactResponse,
    ContactSelectionUpdate,
    ContactUpdate,
)

router = APIRouter(tags=["contacts"])


def _to_response(contact: Contact) -> ContactResponse:
    issues = None
    if contact.issues:
        issues = [i for i in contact.issues.split(",") if i]
    research_status = contact.research.research_status if contact.research else None
    return ContactResponse(
        id=contact.id,
        campaign_id=contact.campaign_id,
        source_row=contact.source_row,
        company_name=contact.company_name,
        email=contact.email,
        website=contact.website,
        industry=contact.industry,
        contact_person=contact.contact_person,
        country=contact.country,
        additional_info=contact.additional_info,
        email_valid=contact.email_valid,
        issues=issues,
        is_duplicate_email=contact.is_duplicate_email,
        is_duplicate_company=contact.is_duplicate_company,
        is_selected=contact.is_selected,
        created_at=contact.created_at,
        research_status=research_status,
    )


@router.get("/campaigns/{campaign_id}/contacts", response_model=list[ContactResponse])
def list_contacts(campaign_id: int, db: Session = Depends(get_db)):
    if db.get(Campaign, campaign_id) is None:
        raise HTTPException(status_code=404, detail="Campaign not found.")
    contacts = db.scalars(
        select(Contact)
        .where(Contact.campaign_id == campaign_id)
        .order_by(Contact.source_row)
    ).all()
    return [_to_response(c) for c in contacts]


@router.get("/contacts/{contact_id}", response_model=ContactResponse)
def get_contact(contact_id: int, db: Session = Depends(get_db)):
    contact = db.get(Contact, contact_id)
    if contact is None:
        raise HTTPException(status_code=404, detail="Contact not found.")
    return _to_response(contact)


@router.patch("/contacts/{contact_id}", response_model=ContactResponse)
def update_contact(contact_id: int, payload: ContactUpdate, db: Session = Depends(get_db)):
    contact = db.get(Contact, contact_id)
    if contact is None:
        raise HTTPException(status_code=404, detail="Contact not found.")
    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(contact, key, value)
    # Re-validate email if it changed.
    if "email" in data:
        from email_validator import EmailNotValidError, validate_email

        try:
            validate_email(contact.email or "", check_deliverability=False)
            contact.email_valid = True
        except EmailNotValidError:
            contact.email_valid = False
    db.commit()
    db.refresh(contact)
    return _to_response(contact)


@router.post("/campaigns/{campaign_id}/contacts", response_model=ContactResponse, status_code=201)
def create_contact(campaign_id: int, payload: ContactCreate, db: Session = Depends(get_db)):
    """Add a single contact manually (manual testing without an Excel file)."""
    if db.get(Campaign, campaign_id) is None:
        raise HTTPException(status_code=404, detail="Campaign not found.")
    if not (payload.company_name or payload.email):
        raise HTTPException(
            status_code=422,
            detail="Provide at least a company name or an email address.",
        )

    from email_validator import EmailNotValidError, validate_email

    issues: list[str] = []
    email_valid = False
    email = (payload.email or "").strip().lower() or None
    if email:
        try:
            validate_email(email, check_deliverability=False)
            email_valid = True
        except EmailNotValidError:
            issues.append("invalid_email")

    # Next source_row continues after the last imported row.
    from sqlalchemy import func

    max_row = db.scalar(
        select(func.max(Contact.source_row)).where(Contact.campaign_id == campaign_id)
    )
    next_row = int(max_row or 0) + 1

    contact = Contact(
        campaign_id=campaign_id,
        source_row=next_row,
        company_name=(payload.company_name or "").strip() or None,
        email=email,
        website=(payload.website or "").strip() or None,
        industry=(payload.industry or "").strip() or None,
        contact_person=(payload.contact_person or "").strip() or None,
        country=(payload.country or "").strip() or None,
        additional_info=(payload.additional_info or "").strip() or None,
        email_valid=email_valid,
        issues=",".join(issues) or None,
        is_selected=True,
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return _to_response(contact)


@router.post("/contacts/selection", status_code=200)
def update_selection(payload: ContactSelectionUpdate, db: Session = Depends(get_db)):
    contacts = db.scalars(select(Contact).where(Contact.id.in_(payload.contact_ids))).all()
    for contact in contacts:
        contact.is_selected = payload.is_selected
    db.commit()
    return {"updated": len(contacts)}


@router.delete("/contacts/{contact_id}", status_code=204)
def delete_contact(contact_id: int, db: Session = Depends(get_db)):
    contact = db.get(Contact, contact_id)
    if contact is None:
        raise HTTPException(status_code=404, detail="Contact not found.")
    db.delete(contact)
    db.commit()
    return None
