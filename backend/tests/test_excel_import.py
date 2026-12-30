"""Import engine tests: mapping, validation, duplicates, empty rows, persistence."""
from __future__ import annotations

import io

import pandas as pd
import pytest

from app.models.campaign import Campaign
from app.models.contact import Contact
from app.services import excel_import


def _xlsx_bytes(rows: list[list], headers: list[str]) -> bytes:
    frame = pd.DataFrame(rows, columns=headers)
    buf = io.BytesIO()
    frame.to_excel(buf, index=False, engine="openpyxl")
    return buf.getvalue()


HEADERS = ["Company Name", "Email Address", "Website", "Industry", "Contact Person", "Country"]


def test_suggest_mapping_recognises_standard_headers():
    mapping = excel_import.suggest_mapping(HEADERS)
    assert mapping["company_name"] == "Company Name"
    assert mapping["email"] == "Email Address"
    assert mapping["website"] == "Website"
    assert mapping["industry"] == "Industry"
    assert mapping["contact_person"] == "Contact Person"
    assert mapping["country"] == "Country"


def test_suggest_mapping_handles_variants():
    mapping = excel_import.suggest_mapping(["Organisation", "E-mail", "URL", "Sector", "Notes"])
    assert mapping["company_name"] == "Organisation"
    assert mapping["email"] == "E-mail"
    assert mapping["website"] == "URL"
    assert mapping["industry"] == "Sector"
    assert mapping["additional_info"] == "Notes"


def test_preview_detects_issues():
    rows = [
        ["Acme Ltd", "info@acme.example", "https://acme.example", "Engineering", "Asha", "India"],
        ["Acme Ltd", "info@acme.example", "", "Engineering", "Asha", "India"],  # dup email+company, no site
        ["Beta Co", "not-an-email", "https://beta.example", "Manufacturing", "Raj", "India"],
        ["", "", "", "", "", ""],
        ["Gamma Inc", "hello@gamma.example", "https://gamma.example", "Retail", "Meera", "India"],
    ]
    parsed = excel_import.read_sheet(_xlsx_bytes(rows, HEADERS), "prospects.xlsx")
    mapping = excel_import.suggest_mapping(parsed.headers)
    preview = excel_import.build_preview(parsed, mapping)

    assert preview["total_rows"] == 5
    assert preview["empty_rows"] == 1
    assert preview["invalid_email_rows"] == [3]
    assert 1 in preview["duplicate_email_rows"] and 2 in preview["duplicate_email_rows"]
    assert 1 in preview["duplicate_company_rows"] and 2 in preview["duplicate_company_rows"]
    assert 2 in preview["missing_website_rows"]
    assert preview["valid_rows"] == 3  # rows 1, 2, 5 have syntactically valid emails
    codes = {i["code"] for i in preview["issues"]}
    assert {"invalid_email", "duplicate_email", "duplicate_company", "missing_website"} <= codes


def test_csv_upload_supported():
    csv_text = "Company Name,Email Address,Website\nAcme,info@acme.example,https://acme.example\n"
    parsed = excel_import.read_sheet(csv_text.encode("utf-8"), "prospects.csv")
    mapping = excel_import.suggest_mapping(parsed.headers)
    preview = excel_import.build_preview(parsed, mapping)
    assert preview["total_rows"] == 1
    assert preview["valid_rows"] == 1


def test_import_persists_and_preserves_row_numbers(db_session):
    campaign = Campaign(name="Test Campaign")
    db_session.add(campaign)
    db_session.commit()
    db_session.refresh(campaign)

    rows = [
        ["Acme Ltd", "info@acme.example", "https://acme.example", "Engineering", "Asha", "India"],
        ["", "", "", "", "", ""],
        ["Beta Co", "team@beta.example", "https://beta.example", "Manufacturing", "Raj", "India"],
    ]
    parsed = excel_import.read_sheet(_xlsx_bytes(rows, HEADERS), "prospects.xlsx")
    mapping = excel_import.suggest_mapping(parsed.headers)
    report = excel_import.import_rows(db_session, campaign.id, parsed, mapping, None)

    assert report["imported"] == 2
    assert report["skipped_empty"] == 1
    contacts = db_session.query(Contact).filter_by(campaign_id=campaign.id).order_by(Contact.source_row).all()
    assert [c.source_row for c in contacts] == [1, 3]  # original row numbers preserved
    assert contacts[0].email_valid is True
    assert contacts[0].company_name == "Acme Ltd"


def test_import_skips_duplicate_emails(db_session):
    campaign = Campaign(name="Dup Campaign")
    db_session.add(campaign)
    db_session.commit()
    db_session.refresh(campaign)

    rows = [
        ["Acme Ltd", "info@acme.example", "https://acme.example", "Engineering", "Asha", "India"],
        ["Acme Clone", "info@acme.example", "https://acme.example", "Engineering", "Asha", "India"],
    ]
    parsed = excel_import.read_sheet(_xlsx_bytes(rows, HEADERS), "prospects.xlsx")
    mapping = excel_import.suggest_mapping(parsed.headers)
    report = excel_import.import_rows(db_session, campaign.id, parsed, mapping, None)

    assert report["imported"] == 1
    assert report["skipped_duplicate_email"] == 1


def test_unsupported_extension_rejected():
    with pytest.raises(excel_import.SpreadsheetError):
        excel_import.validate_upload("data.pdf", 100, 10)


def test_oversized_file_rejected():
    with pytest.raises(excel_import.SpreadsheetError):
        excel_import.validate_upload("data.xlsx", 20 * 1024 * 1024, 10)


def test_empty_file_rejected():
    with pytest.raises(excel_import.SpreadsheetError):
        excel_import.validate_upload("data.xlsx", 0, 10)
