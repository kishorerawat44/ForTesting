"""Tests: AI playground (chat, structured JSON) + manual contact entry."""
from __future__ import annotations

import httpx

from app.services import ai_client


# ---------------------------------------------------------------------------
# extract_json
# ---------------------------------------------------------------------------


def test_extract_json_plain():
    assert ai_client.extract_json('{"a": 1}') == {"a": 1}


def test_extract_json_code_fence():
    assert ai_client.extract_json('```json\n{"a": 2}\n```') == {"a": 2}


def test_extract_json_wrapped_in_prose():
    assert ai_client.extract_json('Here you go: {"a": 3} — done.') == {"a": 3}


def test_extract_json_invalid_returns_none():
    assert ai_client.extract_json("not json at all") is None
    assert ai_client.extract_json(None) is None


# ---------------------------------------------------------------------------
# /api/ai/chat
# ---------------------------------------------------------------------------


def _fake_chat_response(content: str):
    class FakeResp:
        status_code = 200
        text = ""

        def json(self):
            return {"choices": [{"message": {"content": content}}]}

    return FakeResp()


def test_chat_endpoint_success(client, db_session, monkeypatch):
    # Pin a model so no selection error occurs.
    client.put("/api/ai/settings", json={"model": "test-model"})

    monkeypatch.setattr(httpx, "post", lambda *a, **k: _fake_chat_response("Hello from the model"))
    resp = client.post(
        "/api/ai/chat",
        json={"messages": [{"role": "user", "content": "Hello?"}], "temperature": 0.5},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["ok"] is True
    assert body["content"] == "Hello from the model"
    assert body["model"] == "test-model"


def test_chat_endpoint_no_model_selected(client):
    # Ensure no model saved
    client.put("/api/ai/settings", json={"model": ""})
    resp = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "Hi"}]})
    body = resp.json()
    assert body["ok"] is False
    assert body["error"] == "no_model_selected"


def test_chat_endpoint_connection_refused(client, monkeypatch):
    client.put("/api/ai/settings", json={"model": "test-model"})

    def raise_connect(*args, **kwargs):
        raise httpx.ConnectError("refused")

    monkeypatch.setattr(httpx, "post", raise_connect)
    resp = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "Hi"}]})
    body = resp.json()
    assert body["ok"] is False
    assert body["error"] == "connection_refused"
    assert body["diagnosis"]
    assert body["hints"]


# ---------------------------------------------------------------------------
# /api/ai/test-structured
# ---------------------------------------------------------------------------


def test_structured_endpoint_valid_json(client, monkeypatch):
    client.put("/api/ai/settings", json={"model": "test-model"})
    monkeypatch.setattr(
        httpx, "post",
        lambda *a, **k: _fake_chat_response('{"company_name": "Acme", "industry": "Engineering", "summary": "Makes things"}'),
    )
    resp = client.post("/api/ai/test-structured", json={"prompt": "Summarise Acme"})
    body = resp.json()
    assert body["ok"] is True
    assert body["parsed"]["company_name"] == "Acme"


def test_structured_endpoint_invalid_json_is_honest(client, monkeypatch):
    client.put("/api/ai/settings", json={"model": "test-model"})
    monkeypatch.setattr(httpx, "post", lambda *a, **k: _fake_chat_response("Sorry, I cannot do JSON."))
    resp = client.post("/api/ai/test-structured", json={"prompt": "Summarise Acme"})
    body = resp.json()
    assert body["ok"] is False
    assert body["error"] == "invalid_json"
    assert body["diagnosis"]
    assert body["raw"] == "Sorry, I cannot do JSON."


# ---------------------------------------------------------------------------
# manual contacts
# ---------------------------------------------------------------------------


def test_manual_contact_create(client):
    campaign = client.post("/api/campaigns", json={"name": "Manual Test"}).json()
    resp = client.post(
        f"/api/campaigns/{campaign['id']}/contacts",
        json={"company_name": "Acme Ltd", "email": "Info@Acme.example", "website": "https://acme.example"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["company_name"] == "Acme Ltd"
    assert body["email"] == "info@acme.example"
    assert body["email_valid"] is True
    assert body["source_row"] == 1

    # second contact continues the row numbering
    resp2 = client.post(
        f"/api/campaigns/{campaign['id']}/contacts",
        json={"company_name": "Beta Co"},
    )
    assert resp2.json()["source_row"] == 2


def test_manual_contact_invalid_email_flagged_not_rejected(client):
    campaign = client.post("/api/campaigns", json={"name": "Manual Invalid"}).json()
    resp = client.post(
        f"/api/campaigns/{campaign['id']}/contacts",
        json={"company_name": "Bad Email Co", "email": "not-an-email"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["email_valid"] is False
    assert "invalid_email" in (body["issues"] or [])


def test_manual_contact_requires_name_or_email(client):
    campaign = client.post("/api/campaigns", json={"name": "Manual Empty"}).json()
    resp = client.post(f"/api/campaigns/{campaign['id']}/contacts", json={})
    assert resp.status_code == 422


def test_manual_contact_unknown_campaign_404(client):
    resp = client.post("/api/campaigns/9999/contacts", json={"company_name": "X"})
    assert resp.status_code == 404
