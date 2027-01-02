# JN MailPilot — Task Tracker

> Updated as phases complete. A task is only marked done when implemented **and** tested.

## Phase 1 — Foundation ✅ (30 Dec 2026)
- [x] Project structure (backend / frontend / knowledge_base / skills)
- [x] FastAPI backend + health endpoint
- [x] SQLite + SQLAlchemy models + Alembic baseline migration
- [x] React + Vite + TypeScript + Tailwind frontend
- [x] Brand design system (6-colour palette, dark theme default)
- [x] Dashboard shell with 12-section navigation
- [x] Excel upload (.xlsx/.xls/.csv) with column mapping + import report
- [x] start.bat / stop.bat / setup.bat launchers
- [x] README with run + troubleshooting instructions
- [x] Import engine tests (valid, invalid emails, duplicates, missing sites, empty rows) — 17 tests green
- [x] jn-brand-design custom skill (SKILL.md)

## Phase 2 — AI Integration (in progress)
- [x] LM Studio client (OpenAI-compatible), model detection via /v1/models
- [x] Connection test + model selection UI (guided AI Settings screen, 4-step LM Studio guide)
- [x] Plain-English diagnostics for every failure mode (refused, timeout, 404, 401, no models, bad JSON)
- [x] Model test prompt (proves the selected model answers)
- [x] AI settings persistence (settings table; env defaults as fallback)
- [x] check-setup.bat environment diagnostic; hardened setup.bat / start.bat
- [x] Structured JSON output with validation/retry (chat_json + extract_json, tested in Playground)
- [x] AI Playground (manual chat test + structured JSON test) — manual testing tools
- [x] Manual contact entry (no Excel needed) with validation + duplicate flags
- [ ] Studio knowledge base wired into agent prompts

## Phase 3 — Company Research
- [ ] Search provider abstraction
- [ ] Website extraction (httpx + BeautifulSoup, Playwright fallback)
- [ ] Research Agent (Agent 01)
- [ ] Business Analysis Agent (Agent 02)
- [ ] Research dashboard + source tracking
- [ ] Pause / resume controls

## Phase 4 — Email Generation
- [ ] Email Writer Agent (Agent 03)
- [ ] Quality Control Agent (Agent 04)
- [ ] Templates, tone styles, campaign instructions
- [ ] Preview / edit / regenerate (protect manual edits)

## Phase 5 — Approval & Delivery
- [ ] Approval dashboard (all 9 statuses, bulk actions)
- [ ] Hash-verified approval gate (edit invalidates approval)
- [x] Hostinger SMTP integration + settings screen (manual testing: test connection, test email, diagnostics)
- [ ] Persistent sending queue, retries, logs
- [x] Pause / resume / stop / global kill switch (pause switch live in SMTP Settings)
- [x] Test mode (simulated delivery) — default ON

## Phase 6 — Intelligence & Analytics
- [ ] Campaign memory + duplicate-outreach warnings
- [ ] Analytics dashboard (real DB metrics only)
- [ ] IMAP reply detection + conversation history
- [ ] Reports + export

## Cross-cutting
- [x] Security: upload limits, external-content guards, content hashing (Phase 1 scope)
- [ ] Security: credential storage (keyring), prompt-injection guards in agent loop
- [ ] Database backup mechanism
- [x] Full test suite green before each phase sign-off (Phase 1: 17/17)
