"""API smoke tests: health, overview, campaigns, contacts, imports."""
from __future__ import annotations

import io

import pandas as pd


def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"


def test_overview_empty_db(client):
    resp = client.get("/api/overview")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_contacts"] == 0
    assert body["campaigns"] == 0


def test_campaign_crud(client):
    created = client.post("/api/campaigns", json={"name": "Engineering Companies"})
    assert created.status_code == 201
    campaign_id = created.json()["id"]

    listed = client.get("/api/campaigns")
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    fetched = client.get(f"/api/campaigns/{campaign_id}")
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "Engineering Companies"

    updated = client.patch(f"/api/campaigns/{campaign_id}", json={"description": "Phase 1 test"})
    assert updated.status_code == 200
    assert updated.json()["description"] == "Phase 1 test"

    status = client.post(f"/api/campaigns/{campaign_id}/status", json={"status": "active"})
    assert status.status_code == 200
    assert status.json()["status"] == "active"

    missing = client.get("/api/campaigns/99999")
    assert missing.status_code == 404

    deleted = client.delete(f"/api/campaigns/{campaign_id}")
    assert deleted.status_code == 204
    assert client.get(f"/api/campaigns/{campaign_id}").status_code == 404


def test_import_preview_and_confirm(client):
    campaign = client.post("/api/campaigns", json={"name": "Import Test"}).json()
    frame = pd.DataFrame(
        [
            ["Acme Ltd", "info@acme.example", "https://acme.example"],
            ["Beta Co", "bad-email", "https://beta.example"],
        ],
        columns=["Company Name", "Email Address", "Website"],
    )
    buf = io.BytesIO()
    frame.to_excel(buf, index=False, engine="openpyxl")
    buf.seek(0)

    preview = client.post(
        "/api/imports/preview",
        files={"file": ("prospects.xlsx", buf, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
    )
    assert preview.status_code == 200
    body = preview.json()
    assert body["total_rows"] == 2
    assert body["invalid_email_rows"] == [2]

    confirm = client.post(
        "/api/imports/confirm",
        json={
            "campaign_id": campaign["id"],
            "filename": body["filename"],
            "mapping": body["suggested_mapping"],
            "selected_rows": None,
            "skip_duplicates": True,
        },
    )
    assert confirm.status_code == 200
    assert confirm.json()["imported"] == 2

    contacts = client.get(f"/api/campaigns/{campaign['id']}/contacts")
    assert contacts.status_code == 200
    assert len(contacts.json()) == 2

    overview = client.get("/api/overview").json()
    assert overview["total_contacts"] == 2
