from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.campaign import Campaign
from app.models.contact import Contact
from app.schemas.contact import ContactResponse, ContactSelectionUpdate, ContactUpdate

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
