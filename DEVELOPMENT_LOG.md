# JN MailPilot — Development Log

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
