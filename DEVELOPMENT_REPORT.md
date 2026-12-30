# JN MailPilot — Development Report (First Milestone)

**Project:** JN MailPilot — AI-Powered Business Outreach Platform
**Owner:** Kishore Rawat · **Brand:** Jasoda Nandan Studio
**Version:** 1.0 · **Date:** 30 December 2026
**Status:** Environment & feasibility audit complete. No application code written yet — by design (see §24 of the master prompt: audit first, build phase-by-phase).

---

## A. Environment Audit

### A1. Development sandbox (where this audit ran)

| Check | Result |
|---|---|
| OS | Debian 12 (Linux x86_64) — **dev sandbox only** |
| Python | 3.11.2 ✅ (target: 3.11+ on Windows) |
| Node.js | v22.22.3 ✅ (target: 20 LTS+ on Windows) |
| npm | 10.9.8 ✅ |
| Git | 2.39.5 ✅ |
| RAM / Disk | 3.8 GB / 20 GB free (sandbox) |
| GPU | None in sandbox (expected) |
| App dependencies | None installed yet — fresh repo, as expected |
| LM Studio | **Not reachable from sandbox** (`localhost:1234` empty) — expected: LM Studio runs on *your* Windows PC, not in this sandbox |
| Repo state | Empty except `README.md` — clean slate, no legacy code to preserve |

### A2. Your target machine (from the brief — not directly measurable from here)

| Check | Expected |
|---|---|
| CPU | Intel Core i9-12900K — more than sufficient |
| GPU | RTX 4060 Ti 8 GB — good for local LLM inference |
| RAM | 16 GB — adequate; LLM context must be sized carefully (see §F) |
| OS | Windows — all launchers will be `.bat`, paths via `pathlib` |
| LM Studio | Installed; OpenAI-compatible API at `http://localhost:1234/v1` |
| Local model | **Unknown** — must be detected/configured at runtime (Phase 2) |

> **Important:** This sandbox cannot see your Windows PC, LM Studio, or GPU. Everything that touches LM Studio, SMTP, or the Windows filesystem will be built to run on *your* machine and verified there. The sandbox is used for code development and automated tests only.

---

## B. Recommended Project Structure

```
JN-MailPilot/
├── backend/                          # Python / FastAPI
│   ├── app/
│   │   ├── main.py                   # App factory, CORS, router mount
│   │   ├── config.py                 # Settings (pydantic-settings, .env)
│   │   ├── database.py               # SQLAlchemy engine/session (SQLite)
│   │   ├── models/                   # ORM models: campaign, contact,
│   │   │                             # research, email, approval, send_log,
│   │   │                             # suppression, reply, settings
│   │   ├── schemas/                  # Pydantic request/response models
│   │   ├── api/                      # Routers: campaigns, contacts,
│   │   │                             # research, emails, approvals,
│   │   │                             # sending, analytics, settings,
│   │   │                             # knowledge_base, health
│   │   ├── services/                 # Business logic per module
│   │   │   ├── excel_import.py       # Column mapping, validation, dedupe
│   │   │   ├── research.py           # Website fetch + search abstraction
│   │   │   ├── ai_client.py          # LM Studio OpenAI-compatible client
│   │   │   ├── agents/               # research_agent, analysis_agent,
│   │   │   │                         # writer_agent, quality_agent
│   │   │   ├── email_writer.py
│   │   │   ├── quality_control.py
│   │   │   ├── approval.py           # Hash-verified approval gate
│   │   │   ├── smtp_sender.py        # Hostinger SMTP + queue worker
│   │   │   ├── campaign_memory.py    # Cross-campaign contact history
│   │   │   ├── reply_detector.py     # IMAP reply matching (Phase 6)
│   │   │   └── analytics.py
│   │   ├── jobs/                     # Persistent local job queue (SQLite-backed)
│   │   └── utils/                    # security, hashing, logging, prompts
│   ├── alembic/                      # Migrations
│   ├── tests/                        # pytest suite (incl. test-mode SMTP)
│   └── requirements.txt
├── frontend/                         # React + Vite + TypeScript
│   ├── src/
│   │   ├── pages/                    # Overview, Contacts, Research,
│   │   │                             # Campaigns, Approvals, Sent,
│   │   │                             # Replies, Analytics, KnowledgeBase,
│   │   │                             # AISettings, SMTPSettings, Settings
│   │   ├── components/               # Layout, tables, cards, modals
│   │   ├── api/                      # Typed API client
│   │   ├── hooks/
│   │   └── styles/                   # Tailwind + brand tokens
│   └── package.json
├── knowledge_base/
│   └── jasoda_nandan_knowledge.md    # Editable studio knowledge base
├── skills/
│   └── jn-brand-design/              # Custom brand skill (SKILL.md)
├── data/                             # SQLite DB, uploads (git-ignored)
├── scripts/                          # setup / start / stop helpers
├── start.bat  stop.bat  setup.bat    # Windows launchers
├── .env.example
├── README.md
├── TASKS.md
└── DEVELOPMENT_LOG.md
```

**Key architectural decisions**

1. **Backend is the single source of truth.** The frontend holds no business logic and no credentials. All approval enforcement happens server-side (content-hash check at queue time).
2. **SQLite + SQLAlchemy from day one**, with models written to be PostgreSQL-portable later (no SQLite-only types, Alembic migrations).
3. **Persistent job queue in SQLite** — no Redis/Docker needed locally; survives restarts (queue recovery is a tested requirement).
4. **LM Studio via OpenAI-compatible HTTP** (`/v1/chat/completions`, `/v1/models`) — model name auto-detected from `/v1/models`, overridable in settings. No paid cloud API.
5. **Test mode by default:** SMTP sends go to a simulated sink until you explicitly enable real sending. No real emails during development.
6. **Brand tokens as code:** the six brand colours live in one Tailwind theme file + CSS variables; dark theme default, light theme secondary.

---

## C. Required Installations

### On your Windows PC (one-time)

| Tool | Version | Purpose |
|---|---|---|
| Python | 3.11+ (3.12 recommended) | Backend |
| Node.js | 20 LTS+ | Frontend (Vite) |
| LM Studio | Latest | Local LLM server on `:1234` |
| A local model | Any chat model you prefer (e.g. Qwen / Llama / Mistral class) | AI agents — detected at runtime, not assumed |
| Git | Latest | Version control |

### Python packages (`backend/requirements.txt`, Phase 1)

`fastapi`, `uvicorn`, `pydantic`, `pydantic-settings`, `sqlalchemy`, `alembic`, `pandas`, `openpyxl`, `xlrd` (for `.xls`), `email-validator`, `httpx`, `beautifulsoup4`, `openai` (LM Studio client), `python-multipart` (uploads), `python-dotenv`, `keyring` (Windows Credential Manager for SMTP password), `pytest`, `pytest-asyncio`, `respx` (HTTP mocking in tests).

### Frontend packages (`frontend/package.json`, Phase 1)

`react`, `react-dom`, `react-router-dom`, `vite`, `typescript`, `tailwindcss`, `postcss`, `autoprefixer`, `lucide-react`, `recharts`, `axios` (or native fetch wrapper), `@tanstack/react-query` (server state).

> No paid dependencies. No Docker. No Redis.

---

## D. Selected Skills and Their Licences

All six candidate repositories were checked for availability and licence via the GitHub API (30 Dec 2026). **Nothing has been downloaded or executed yet** — per your instruction, we inspect before installing.

| Repository | Licence | Stars | Verdict |
|---|---|---|---|
| `nexu-io/open-design` | Apache-2.0 | ~114k | **Reference only.** Large collaborative design workspace — useful for design principles, too heavy to adopt wholesale. |
| `guanyang/open-agent-hub` | MIT | ~1k | **Optional.** CLI for managing agent capabilities — not needed for v1; skip unless we want skill distribution tooling. |
| `Junaid-PK/frontend-design-skill` | Apache-2.0 | 5 | **Candidate.** Task-focused SaaS UI design skill — small and directly relevant; inspect `SKILL.md` in Phase 1. |
| `hidekatsu-izuno/design-system-skills` | MIT | 6 | **Candidate.** Design-system oriented; inspect in Phase 1. |
| `spiralcrew-ou/profilespider-agent-skills` | MIT | 12 | **Candidate.** 24 skills incl. lead qualification & company research — relevant to Phases 3–4; inspect, cherry-pick. |
| `zedxter/utility-belt` | MIT | 8 | **Candidate.** General agent skills; inspect for utility patterns. |

**Plan:** In Phase 1, fetch only the `SKILL.md` files (no script execution) from the four candidates, evaluate compatibility, and author our own **`skills/jn-brand-design/SKILL.md`** containing the Jasoda Nandan palette, typography guidance, and UI rules. LM Studio does not execute `SKILL.md` files — the skill is consumed by the coding agent (me) and mirrored into the app as brand tokens + a prompt-context loader, so the *application* also respects the brand rules at runtime.

---

## E. Development Phases

| Phase | Scope | Exit criteria |
|---|---|---|
| **1 — Foundation** | Project structure, FastAPI backend, React frontend, SQLite + Alembic, brand design system, dashboard shell, Excel upload + preview | App launches via `start.bat`; upload a sample `.xlsx` and see a validated preview with import report |
| **2 — AI Integration** | LM Studio connection, model detection/selection, connection test, structured JSON output, knowledge base (editable in-app), AI settings | "Test connection" passes against your LM Studio; a sample structured AI call returns valid JSON |
| **3 — Company Research** | Search abstraction, website extraction (httpx + BeautifulSoup, Playwright fallback), Research + Analysis agents, research dashboard, source tracking | Research a sample company end-to-end; sources + timestamps stored; failures marked honestly |
| **4 — Email Generation** | Writer + Quality agents, templates, personalisation, preview/edit, regeneration | Generate → QC score → edit → regenerate without overwriting manual edits |
| **5 — Approval & Delivery** | Approval dashboard, hash-verified approval gate, Hostinger SMTP, sending queue, logs, pause/stop/kill switch | Unapproved/edited-after-approval emails **cannot** queue (tested); test-mode send works; real send only after your explicit authorisation |
| **6 — Intelligence & Analytics** | Campaign memory, duplicate-outreach detection, analytics, IMAP reply detection, reports/export | Re-uploading a contacted company triggers a warning; analytics reflect real DB records |

Each phase ends with tests (see §21 of the brief) before the next begins. Progress is tracked in `TASKS.md` and `DEVELOPMENT_LOG.md`.

---

## F. Potential Technical Problems & Mitigations

| # | Risk | Mitigation |
|---|---|---|
| 1 | **LM Studio model unknown / weak at JSON** | Runtime model detection via `/v1/models`; structured-output validation with retry + repair; clear error if the model can't follow the schema. Never assume a model. |
| 2 | **16 GB RAM limits context size** | Keep research context summarised (extract → condense → prompt); configurable context budget; no full-page dumps into prompts. |
| 3 | **Web research blocked / slow sites** | Timeouts, per-domain politeness delays, honest `Failed` / `Partially Completed` statuses; Playwright only as fallback. Never bypass access restrictions. |
| 4 | **Prompt injection via websites / Excel** | All external content treated as untrusted data: wrapped in delimiters, stripped of instruction-like patterns, agents have no tool access to sending. Sending requires human approval + hash check. |
| 5 | **Accidental real email sends** | Test mode default (simulated sink); real SMTP requires explicit enable + your approval per email; duplicate-send prevention; global kill switch. |
| 6 | **SMTP credentials exposure** | Stored in Windows Credential Manager (`keyring`), never in code/frontend/logs; `.env` git-ignored. |
| 7 | **Duplicate outreach across campaigns** | Campaign memory table; pre-send suppression check; warnings on re-upload. |
| 8 | **Sandbox ≠ your Windows PC** | All code Windows-compatible; verification steps documented for your machine; nothing POSIX-only. |
| 9 | **Brand PDF not supplied** | Palette taken from the brief; `jn-brand-design` skill records it; PDF can be dropped in later and tokens updated in one place. |
| 10 | **Excel column chaos** | Fuzzy column mapping with manual correction UI; original row numbers preserved; nothing silently discarded. |

---

## G. Proposed First Milestone (Phase 1 — Foundation)

**Goal:** A runnable skeleton you can see and click.

1. Repo structure as in §B; `requirements.txt`, `package.json`, `.env.example`, `.gitignore`.
2. FastAPI backend with health endpoint, SQLite + SQLAlchemy models, Alembic baseline.
3. React + Vite + TypeScript + Tailwind frontend with the Jasoda Nandan brand theme (Midnight `#07131C`, Champagne Gold `#C28A2A`, Peacock Teal `#047E75`, Feather Green `#347F2D`, Feather Blue `#071B70`, Warm Ivory `#F3F0E7`), dark theme default.
4. Dashboard shell with the 12-section navigation (Overview functional with real DB counts; other sections present but marked as upcoming phases — no fake data).
5. Excel upload (`.xlsx` / `.xls` / `.csv`) with column mapping, email validation, duplicate/empty-row detection, and an import report.
6. `start.bat` / `stop.bat` / `setup.bat` launchers; README with run + troubleshooting instructions.
7. Automated tests for the import engine (valid file, invalid emails, duplicates, missing websites, empty rows).

**What Phase 1 will NOT include:** AI calls, web research, email generation, SMTP sending. Those arrive in Phases 2–5, each tested before the next.

---

### Next step

Reply **"Proceed with Phase 1"** (or tell me what to adjust) and I will build the foundation exactly as above. I will not send any real emails, use any real contacts, or touch SMTP credentials during development.
