"""LM Studio (OpenAI-compatible) connection client with plain-English diagnostics.

LM Studio exposes an OpenAI-compatible API on the operator's own machine
(default http://localhost:1234/v1). This module probes it, lists models, sends
test prompts, and translates every failure into a plain-English diagnosis with
concrete next steps — so the UI can guide the user instead of showing a stack trace.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

import httpx

DEFAULT_BASE_URL = "http://localhost:1234/v1"

# Keys in the settings table (stored via the settings API)
KEY_BASE_URL = "ai.base_url"
KEY_API_KEY = "ai.api_key"
KEY_MODEL = "ai.model"


@dataclass
class AIConfig:
    base_url: str
    api_key: str
    model: str


@dataclass
class ProbeResult:
    ok: bool = False
    reachable: bool = False
    base_url: str = ""
    models: list[str] = field(default_factory=list)
    error: str | None = None
    diagnosis: str | None = None
    hints: list[str] = field(default_factory=list)
    elapsed_ms: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "reachable": self.reachable,
            "base_url": self.base_url,
            "models": self.models,
            "error": self.error,
            "diagnosis": self.diagnosis,
            "hints": self.hints,
            "elapsed_ms": self.elapsed_ms,
        }


@dataclass
class PromptResult:
    ok: bool = False
    reply: str | None = None
    error: str | None = None
    diagnosis: str | None = None
    hints: list[str] = field(default_factory=list)
    elapsed_ms: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "reply": self.reply,
            "error": self.error,
            "diagnosis": self.diagnosis,
            "hints": self.hints,
            "elapsed_ms": self.elapsed_ms,
        }


def normalize_base_url(base_url: str | None) -> str:
    """Accept messy user input and produce a usable base URL."""
    raw = (base_url or "").strip().rstrip("/")
    if not raw:
        return DEFAULT_BASE_URL
    if not raw.startswith(("http://", "https://")):
        raw = "http://" + raw
    if not raw.endswith("/v1"):
        raw = raw + "/v1"
    return raw


# ---------------------------------------------------------------------------
# Effective configuration (DB overrides env defaults)
# ---------------------------------------------------------------------------


def get_ai_config(db) -> AIConfig:
    """Effective AI config: settings table first, then env defaults."""
    from app.config import settings
    from app.models.settings_entry import SettingsEntry

    def _get(key: str) -> str | None:
        entry = db.query(SettingsEntry).filter(SettingsEntry.key == key).first()
        if entry is None or entry.value is None:
            return None
        value = entry.value
        return value if isinstance(value, str) else str(value)

    return AIConfig(
        base_url=normalize_base_url(_get(KEY_BASE_URL) or settings.lm_studio_base_url),
        api_key=_get(KEY_API_KEY) or settings.lm_studio_api_key,
        model=_get(KEY_MODEL) or settings.lm_studio_model,
    )


def save_ai_config(db, *, base_url: str | None, api_key: str | None, model: str | None) -> AIConfig:
    """Persist AI settings (settings table). Returns the new effective config."""
    from app.models.settings_entry import SettingsEntry

    def _set(key: str, value: str | None) -> None:
        entry = db.query(SettingsEntry).filter(SettingsEntry.key == key).first()
        if entry is None:
            entry = SettingsEntry(key=key, value=value)
            db.add(entry)
        else:
            entry.value = value

    if base_url is not None:
        _set(KEY_BASE_URL, normalize_base_url(base_url))
    if api_key is not None:
        _set(KEY_API_KEY, api_key.strip() or None)
    if model is not None:
        _set(KEY_MODEL, model.strip() or None)
    db.commit()
    return get_ai_config(db)


# ---------------------------------------------------------------------------
# Diagnostics
# ---------------------------------------------------------------------------

_CONNECT_HINTS = [
    "Open LM Studio on your PC (it must run on the same machine as this app).",
    "Go to the Developer tab and click 'Start Server'.",
    "Check the port shown there is 1234 — if different, update the Base URL.",
    "Browser check: open http://localhost:1234/v1/models — it should show JSON.",
]

_WRONG_PATH_HINTS = [
    "The Base URL should point at LM Studio's API root, ending in /v1 (e.g. http://localhost:1234/v1).",
    "If you pasted a full endpoint, remove everything after /v1.",
]

_AUTH_HINTS = [
    "LM Studio usually needs no API key — leave the field as 'lm-studio'.",
    "If you enabled an API key in LM Studio, paste the same value here.",
]

_NO_MODELS_HINTS = [
    "In LM Studio's server tab, load a model from the model picker.",
    "Wait for the model to finish loading, then test again.",
]


def _diagnose_http_error(status_code: int, body: str, base_url: str) -> tuple[str, list[str]]:
    snippet = (body or "").strip()[:200]
    if status_code in (401, 403):
        return (
            "LM Studio rejected the API key.",
            _AUTH_HINTS,
        )
    if status_code == 404:
        return (
            f"The address {base_url} doesn't look like an LM Studio API (404).",
            _WRONG_PATH_HINTS,
        )
    if status_code >= 500:
        return (
            f"LM Studio returned a server error ({status_code}). It may still be starting or the model failed to load.",
            ["Wait a few seconds and retry.", "Check the LM Studio window for load errors."],
        )
    return (
        f"LM Studio returned an unexpected status {status_code}: {snippet or 'no detail'}",
        ["Try again, or restart the LM Studio server."],
    )


# ---------------------------------------------------------------------------
# Probes
# ---------------------------------------------------------------------------


def probe_connection(
    base_url: str | None,
    api_key: str | None = None,
    timeout: float = 4.0,
) -> ProbeResult:
    """Check whether LM Studio is reachable and list its models."""
    url = normalize_base_url(base_url)
    result = ProbeResult(base_url=url)
    t0 = time.monotonic()
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}

    try:
        response = httpx.get(f"{url}/models", headers=headers, timeout=timeout)
    except httpx.ConnectError:
        result.elapsed_ms = int((time.monotonic() - t0) * 1000)
        result.error = "connection_refused"
        result.diagnosis = f"Nothing is listening at {url}."
        result.hints = _CONNECT_HINTS
        return result
    except httpx.TimeoutException:
        result.elapsed_ms = int((time.monotonic() - t0) * 1000)
        result.error = "timeout"
        result.diagnosis = f"LM Studio did not respond within {timeout:.0f} seconds at {url}."
        result.hints = [
            "Make sure LM Studio is open and the server was started.",
            "If the machine is busy loading a model, wait and retry.",
        ]
        return result
    except httpx.HTTPError as exc:
        result.elapsed_ms = int((time.monotonic() - t0) * 1000)
        result.error = str(exc)
        result.diagnosis = "Could not reach LM Studio."
        result.hints = _CONNECT_HINTS
        return result

    result.elapsed_ms = int((time.monotonic() - t0) * 1000)

    if response.status_code != 200:
        result.diagnosis, result.hints = _diagnose_http_error(
            response.status_code, response.text, url
        )
        result.error = f"HTTP {response.status_code}"
        return result

    try:
        payload = response.json()
    except ValueError:
        result.diagnosis = f"{url} answered, but not with JSON — that doesn't look like LM Studio's API."
        result.hints = _WRONG_PATH_HINTS
        result.error = "invalid_json"
        return result

    models = [
        str(m.get("id"))
        for m in payload.get("data", [])
        if isinstance(m, dict) and m.get("id")
    ]
    result.reachable = True
    result.models = models

    if not models:
        result.diagnosis = "Connected to LM Studio, but no model is loaded."
        result.hints = _NO_MODELS_HINTS
        result.error = "no_models"
        return result

    result.ok = True
    return result


def test_prompt(
    base_url: str | None,
    model: str,
    api_key: str | None = None,
    timeout: float = 60.0,
) -> PromptResult:
    """Send a tiny chat completion to prove the chosen model actually answers."""
    url = normalize_base_url(base_url)
    result = PromptResult()
    t0 = time.monotonic()
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a connectivity test. Answer minimally."},
            {"role": "user", "content": "Reply with exactly: OK"},
        ],
        "temperature": 0,
        "max_tokens": 16,
        "stream": False,
    }

    try:
        response = httpx.post(
            f"{url}/chat/completions", json=body, headers=headers, timeout=timeout
        )
    except httpx.ConnectError:
        result.elapsed_ms = int((time.monotonic() - t0) * 1000)
        result.error = "connection_refused"
        result.diagnosis = f"Nothing is listening at {url}."
        result.hints = _CONNECT_HINTS
        return result
    except httpx.TimeoutException:
        result.elapsed_ms = int((time.monotonic() - t0) * 1000)
        result.error = "timeout"
        result.diagnosis = f"LM Studio did not answer within {timeout:.0f}s — the model may still be loading."
        result.hints = [
            "Wait for the model to finish loading in LM Studio and retry.",
            "Smaller models respond faster — try a smaller one if this repeats.",
        ]
        return result
    except httpx.HTTPError as exc:
        result.elapsed_ms = int((time.monotonic() - t0) * 1000)
        result.error = str(exc)
        result.diagnosis = "Could not reach LM Studio."
        result.hints = _CONNECT_HINTS
        return result

    result.elapsed_ms = int((time.monotonic() - t0) * 1000)

    if response.status_code != 200:
        detail = response.text[:300]
        if response.status_code == 404:
            result.diagnosis = (
                f"The model '{model}' was not found on the server. "
                "It may have been unloaded in LM Studio."
            )
            result.hints = [
                "Reload the model in LM Studio's server tab, or pick another model.",
            ]
            result.error = f"HTTP 404: {detail}"
            return result
        result.diagnosis, result.hints = _diagnose_http_error(
            response.status_code, response.text, url
        )
        result.error = f"HTTP {response.status_code}"
        return result

    try:
        payload = response.json()
        content = payload["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError):
        result.error = "invalid_response"
        result.diagnosis = "LM Studio answered, but not in the expected chat format."
        result.hints = [
            "Make sure the selected model is a chat/instruct model.",
            "Try another model from the list.",
        ]
        return result

    result.ok = True
    result.reply = str(content).strip()
    return result
