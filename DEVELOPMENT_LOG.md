# JN MailPilot — Development Log

## 2027-01-02 — Fix Windows batch launchers (check-setup.bat exited mid-run)
**Reported:** double-clicking check-setup.bat "installs a little, then closes".
**Root causes found in all four .bat files:**
1. **LF-only line endings** — the repo had Unix LF; cmd.exe requires CRLF and misparses LF batches (blocks/labels break, script dies part-way).
2. **UTF-8 em-dashes** — non-ASCII bytes are read in the OEM codepage, corrupting lines.
3. **Unix `head` command** in check-setup.bat — `head` doesn't exist on Windows; replaced with `findstr "id"`.
4. Nested `if/else` with parenthesized blocks containing expressions — replaced with flat goto-style labels (no parentheses in the parser's path).

**Fixed:** all four launchers (check-setup.bat, setup.bat, start.bat, stop.bat) rewritten: pure ASCII, CRLF, goto-based control flow, no Unix commands. start.bat now uses `start /D <dir>` (paths with spaces), wait loops use `ping -n 2` instead of `timeout` (no stdin issues). Added `.gitattributes` (`*.bat text eol=crlf`) so the CRLF endings are preserved by Git forever.

**Verified:** byte audit (CRLF only, zero non-ASCII), all goto targets resolve, 56 pytest green, tsc clean, backend compileall clean, preview healthy.


## 2027-01-02 — SMTP Settings screen (manual testing tools)
**Request:** same manual-testing treatment as AI Settings for SMTP; add manual functions everywhere testable.

**Built:**
- `services/smtp_service.py` — Hostinger SMTP config (DB-backed, env fallback), password in OS credential store (keyring) with DB fallback, never returned by API. `probe_smtp()` (connect → EHLO → STARTTLS → login) with plain-English diagnostics for host-not-found, refused, timeout, auth-failed, STARTTLS-unsupported, TLS-failed, recipient-refused, disconnected, SMTP codes. `send_test_email()` — simulated when test mode ON, real when OFF. Global pause/resume switch.
- `api/smtp_settings.py` — GET /api/smtp/status (no password), POST /api/smtp/test-connection, PUT /api/smtp/settings, POST /api/smtp/test-email, POST /api/smtp/pause.
- **SMTP Settings page** — Hostinger form (host/port/STARTTLS/username/password/sender/daily limit/interval), test-mode banner, test connection with diagnosis, send test email (simulate vs real warned), global kill switch.
- 56 pytest tests (16 new). Live: status/save/password-not-leaked/simulated-send/pause-resume verified; real Hostinger unreachable from sandbox → clean diagnosis.


## 2027-01-02 — Manual testing tools (AI Playground + manual contacts)
**Request:** add manual-testing functions so the app can be tested normally without Excel / without waiting for agents.

**Built:**
- `ai_client.chat()` general chat completions with the same diagnostics; `chat_json()` + `extract_json()` for structured-JSON testing (code-fence/prose extraction, honest invalid_json diagnosis).
- `/api/ai/chat` + `/api/ai/test-structured` endpoints (no-model-selected and connection failures produce plain-English guidance).
- **AI Playground** page: manual chat box (temperature slider, sample prompt), and a structured-JSON test with pretty-printed result. Added to sidebar.
- **Manual contact entry**: POST `/api/campaigns/{id}/contacts` + "Add contact manually" form in CampaignDetail (company, email, website, industry, contact person, country). Invalid emails kept + flagged; source_row continues numbering.
- 40 pytest tests green (13 new). Mock LM Studio verified chat → "OK" and honest invalid_json for structured test.


## 2027-01-02 — Guided LM Studio connection + setup hardening
**Problem reported:** user couldn't set up / couldn't connect to LM Studio. Diagnosis: connection flow was manual and failure modes had no guidance; setup scripts failed silently.

**Built:**
- `backend/app/services/ai_client.py` — LM Studio client with plain-English diagnostics. Every failure (connection refused, timeout, 404 wrong path, 401 auth, no model loaded, invalid JSON, missing model 404) maps to a human diagnosis + concrete fix hints. Test data: mock LM Studio verified all paths.
- `backend/app/api/ai_settings.py` — `GET /api/ai/status` (live probe), `POST /api/ai/test-connection`, `POST /api/ai/test-prompt`, `PUT /api/ai/settings` (persisted in settings table; env defaults as fallback). Base URL normalization: accepts `localhost:1234`, `http://localhost:1234`, full URL — adds missing `http://` and `/v1`.
- Frontend `pages/AISettings.tsx` — real AI Settings screen replacing the Phase 2 placeholder: 4-step LM Studio setup guide with progress states, connection status card, test-connection with detailed diagnosis + hints, auto-populated model picker, "Test model" prompt button, save button, browser-check link to `/v1/models`.
- `check-setup.bat` — PASS/FAIL diagnostic for Python, backend venv/deps, Node, frontend deps, .env, running servers and LM Studio reachability.
- `setup.bat` — rewritten: finds Python via `py` or `python`, clear errors with install links, numbered progress, runs Alembic migrations, safe to re-run.
- `start.bat` — rewritten: preflight checks with guidance, port-in-use warnings, waits for backend health (curl loop) and frontend port before opening the browser.
- README: new "Connect LM Studio (AI)" guided section + troubleshooting rows for every connection failure.

**Verified:**
- 27/27 pytest (10 new AI-client tests: URL normalization, refused/timeout/404/401/no-models diagnostics, prompt success, ghost-model 404, status+save roundtrip).
- Mock LM Studio on :1234: test-connection found 2 models; test-prompt `qwen2.5-7b-instruct` → "OK"; ghost model → plain-English 404 diagnosis.
- Real preview: `/api/ai/status` honest "Nothing is listening…" diagnosis with hints (no LM Studio in sandbox — expected); UI compiled and served.

**Note:** dev sandbox cannot see the user's PC — the connection screen is built for their machine.


## 2026-12-30 — Phase 1: Foundation (complete)
**Built:**
- Backend: FastAPI app (`backend/app/main.py`), settings via pydantic-settings, SQLite + SQLAlchemy 2.0 (9 tables: campaigns, contacts, research_profiles, email_drafts, send_logs, contact_history, suppression_list, settings, jobs), Alembic baseline migration `0001_initial`, routers: health, overview, campaigns, contacts, imports, knowledge-base, settings.
- Excel import engine (`backend/app/services/excel_import.py`): .xlsx/.xls/.csv parsing, header-row detection with scoring, fuzzy column mapping (aliases + token overlap), email syntax validation, duplicate email/company detection, empty-row + missing-website detection, preview → confirm flow, import report, original row numbers preserved, invalid rows kept and flagged (never silently discarded).
- Security utils: SHA-256 content hashing (for the Phase 5 approval gate), prompt-injection pattern detection, external-content wrappers.
- Frontend: React 18 + Vite 6 + TS + Tailwind, brand tokens (Midnight/Champagne Gold/Peacock Teal/Feather Green/Feather Blue/Warm Ivory), 12-section sidebar, Overview (real DB metrics), Campaigns (create/pause/activate/archive), CampaignDetail (upload → preview → mapping → import report → contacts table), Contacts, Knowledge Base editor; placeholders honestly labelled by phase.
- Custom skill `skills/jn-brand-design/SKILL.md` (palette, typography, component rules, do/don't).
- Launchers: setup.bat, start.bat, stop.bat + README (quick start, config, tests, troubleshooting).

**Verified:**
- `pytest`: 17/17 green (import engine, API, security helpers).
- `tsc --noEmit` + `vite build`: clean.
- End-to-end over HTTP: campaign created → xlsx uploaded → preview flagged every issue (dup email/company, invalid email, empty row, missing website) → confirm imported 3 contacts with original row numbers → overview counts reflect DB.
- Dev server preview check: binds 0.0.0.0 in sandbox, handles proxy hosts; fixed a subtle issue where `tsc -b` emitted a stale `vite.config.js` that Vite loaded instead of the `.ts` (removed project references, `build` now `tsc --noEmit && vite build`).

**Decisions:**
- One contact list + metadata per campaign; drafts reference both contact and campaign.
- EmailDraft keeps `content_hash` + `approved_hash` from day one so Phase 5 enforcement needs no migration.
- Import preview tokens are in-memory (local single-user app); document that a backend restart invalidates previews.

**Not done (by design):** AI calls, research, email generation, approval UI, SMTP — Phases 2–5. No real emails sent. No credentials touched.

## 2026-12-30 — Environment & feasibility audit (pre-Phase 1)
- Inspected repo: empty except `README.md` (commit `d363a2f`). Clean slate.
- Sandbox: Debian 12, Python 3.11.2, Node v22.22.3, npm 10.9.8, Git 2.39.5. No app dependencies installed.
- LM Studio not reachable from sandbox (expected — it runs on the Windows target PC).
- Checked 6 candidate design-skill repos: all available on GitHub; licences MIT / Apache-2.0. Nothing downloaded or executed yet.
- Delivered `DEVELOPMENT_REPORT.md` (audit A–G), `TASKS.md`, studio knowledge base template, `.env.example`.
- No real emails sent. No credentials used. No real contacts used.
