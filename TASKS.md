# JN MailPilot — Task Tracker

> Updated as phases complete. A task is only marked done when implemented **and** tested.

## Phase 1 — Foundation
- [ ] Project structure (backend / frontend / knowledge_base / skills)
- [ ] FastAPI backend + health endpoint
- [ ] SQLite + SQLAlchemy models + Alembic baseline migration
- [ ] React + Vite + TypeScript + Tailwind frontend
- [ ] Brand design system (6-colour palette, dark theme default)
- [ ] Dashboard shell with 12-section navigation
- [ ] Excel upload (.xlsx/.xls/.csv) with column mapping + import report
- [ ] start.bat / stop.bat / setup.bat launchers
- [ ] README with run + troubleshooting instructions
- [ ] Import engine tests (valid, invalid emails, duplicates, missing sites, empty rows)

## Phase 2 — AI Integration
- [ ] LM Studio client (OpenAI-compatible), model detection via /v1/models
- [ ] Connection test + model selection UI
- [ ] Structured JSON output with validation/retry
- [ ] Studio knowledge base editable in-app
- [ ] AI settings screen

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
- [ ] Hostinger SMTP integration + settings screen
- [ ] Persistent sending queue, retries, logs
- [ ] Pause / resume / stop / global kill switch
- [ ] Test mode (simulated delivery) — default ON

## Phase 6 — Intelligence & Analytics
- [ ] Campaign memory + duplicate-outreach warnings
- [ ] Analytics dashboard (real DB metrics only)
- [ ] IMAP reply detection + conversation history
- [ ] Reports + export

## Cross-cutting
- [ ] jn-brand-design custom skill (SKILL.md)
- [ ] Security: input validation, upload limits, credential storage, prompt-injection guards
- [ ] Database backup mechanism
- [ ] Full test suite green before each phase sign-off
