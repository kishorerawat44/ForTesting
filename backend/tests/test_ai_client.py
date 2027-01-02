"""AI connection tests: URL normalization, probe diagnostics, save/status API."""
from __future__ import annotations

import httpx
import pytest

from app.services import ai_client


def test_normalize_base_url_variants():
    assert ai_client.normalize_base_url("http://localhost:1234") == "http://localhost:1234/v1"
    assert ai_client.normalize_base_url("http://localhost:1234/v1") == "http://localhost:1234/v1"
    assert ai_client.normalize_base_url("localhost:1234") == "http://localhost:1234/v1"
    assert ai_client.normalize_base_url("") == "http://localhost:1234/v1"
    assert ai_client.normalize_base_url(" http://127.0.0.1:1234/v1/ ") == "http://127.0.0.1:1234/v1"


def test_probe_connection_refused(monkeypatch):
    def raise_connect(*args, **kwargs):
        raise httpx.ConnectError("refused")

    monkeypatch.setattr(httpx, "get", raise_connect)
    result = ai_client.probe_connection("http://localhost:1234/v1")
    assert result.ok is False
    assert result.reachable is False
    assert result.error == "connection_refused"
    assert result.diagnosis and "Nothing is listening" in result.diagnosis
    assert any("Start Server" in h for h in result.hints)


def test_probe_success_lists_models(monkeypatch):
    class FakeResp:
        status_code = 200
        text = "{}"

        def json(self):
            return {"data": [{"id": "qwen2.5-7b-instruct"}, {"id": "llama-3.1-8b"}]}

    monkeypatch.setattr(httpx, "get", lambda *a, **k: FakeResp())
    result = ai_client.probe_connection("http://localhost:1234/v1")
    assert result.ok is True
    assert result.models == ["qwen2.5-7b-instruct", "llama-3.1-8b"]


def test_probe_no_models_loaded(monkeypatch):
    class FakeResp:
        status_code = 200
        text = "{}"

        def json(self):
            return {"data": []}

    monkeypatch.setattr(httpx, "get", lambda *a, **k: FakeResp())
    result = ai_client.probe_connection("http://localhost:1234/v1")
    assert result.ok is False
    assert result.error == "no_models"
    assert result.diagnosis and "no model is loaded" in result.diagnosis.lower()


def test_probe_404_wrong_path(monkeypatch):
    class FakeResp:
        status_code = 404
        text = "not found"

        def json(self):
            return {}

    monkeypatch.setattr(httpx, "get", lambda *a, **k: FakeResp())
    result = ai_client.probe_connection("http://localhost:1234/v1")
    assert result.ok is False
    assert "doesn't look like an LM Studio API" in (result.diagnosis or "")
    assert any("/v1" in h for h in result.hints)


def test_probe_401_auth(monkeypatch):
    class FakeResp:
        status_code = 401
        text = "unauthorized"

        def json(self):
            return {}

    monkeypatch.setattr(httpx, "get", lambda *a, **k: FakeResp())
    result = ai_client.probe_connection("http://localhost:1234/v1", "bad-key")
    assert result.ok is False
    assert "API key" in (result.diagnosis or "")


def test_test_prompt_success(monkeypatch):
    class FakeResp:
        status_code = 200
        text = ""

        def json(self):
            return {"choices": [{"message": {"content": "OK"}}]}

    monkeypatch.setattr(httpx, "post", lambda *a, **k: FakeResp())
    result = ai_client.test_prompt("http://localhost:1234/v1", "qwen2.5-7b-instruct")
    assert result.ok is True
    assert result.reply == "OK"


def test_test_prompt_model_missing(monkeypatch):
    class FakeResp:
        status_code = 404
        text = "model not found"

        def json(self):
            return {}

    monkeypatch.setattr(httpx, "post", lambda *a, **k: FakeResp())
    result = ai_client.test_prompt("http://localhost:1234/v1", "ghost-model")
    assert result.ok is False
    assert "ghost-model" in (result.diagnosis or "")


def test_ai_status_and_save_roundtrip(client, db_session, monkeypatch):
    class FakeResp:
        status_code = 200
        text = "{}"

        def json(self):
            return {"data": [{"id": "test-model"}]}

    monkeypatch.setattr(httpx, "get", lambda *a, **k: FakeResp())

    resp = client.get("/api/ai/status")
    assert resp.status_code == 200
    body = resp.json()
    assert body["probe"]["ok"] is True
    assert "test-model" in body["probe"]["models"]

    saved = client.put("/api/ai/settings", json={"model": "test-model", "base_url": "localhost:1234"})
    assert saved.status_code == 200
    assert saved.json()["model"] == "test-model"
    assert saved.json()["base_url"] == "http://localhost:1234/v1"


def test_ai_test_connection_endpoint(client, monkeypatch):
    def raise_connect(*args, **kwargs):
        raise httpx.ConnectError("refused")

    monkeypatch.setattr(httpx, "get", raise_connect)
    resp = client.post("/api/ai/test-connection", json={"base_url": "http://localhost:1234/v1"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["ok"] is False
    assert body["diagnosis"]
    assert body["hints"]
