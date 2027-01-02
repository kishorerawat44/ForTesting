# JN MailPilot

AI-powered business outreach platform for **Jasoda Nandan Studio** — research companies,
generate personalised outreach emails, review and approve them, then send through
Hostinger SMTP.

**Status:** Phase 1 (Foundation) complete — backend, database, brand design system,
dashboard shell, campaign management, Excel/CSV import with validation.
See `DEVELOPMENT_REPORT.md` for the roadmap (Phases 2–6) and `TASKS.md` for live progress.

## Quick start (Windows)

```bat
setup.bat        REM one-time: creates venv, installs deps, creates .env, runs migrations
start.bat        REM starts backend (:8000) + frontend (:5173), waits for health, opens dashboard
stop.bat         REM stops both servers
check-setup.bat  REM diagnoses any problem (Python, Node, deps, ports, LM Studio)
```

Then open **http://127.0.0.1:5173**.

### Manual start (any OS)

```bash
# Backend
cd backend
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt   # Windows
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# Frontend (second terminal)
cd frontend
npm install
npm run dev
```

API docs: http://127.0.0.1:8000/docs

## What works in Phase 1

| Feature | Status |
|---|---|
| Campaigns (create, activate, pause, archive, delete) | ✅ |
| Excel / CSV upload (.xlsx, .xls, .csv) with header detection + auto column mapping | ✅ |
| Email validation, duplicate email/company detection, empty rows, missing websites | ✅ |
| Import preview + manual mapping adjustment + import report (nothing silently dropped) | ✅ |
| Contacts per campaign with original Excel row numbers preserved | ✅ |
| Overview dashboard — all metrics from real database records | ✅ |
| Studio knowledge base editor (file-backed, `knowledge_base/jasoda_nandan_knowledge.md`) | ✅ |
| Brand design system (Midnight / Champagne Gold / Teal / Green / Blue / Ivory) | ✅ |
| 12-section navigation shell | ✅ |
| AI Settings — guided LM Studio connection (test connection, model auto-detect, test prompt, save) | ✅ |
| AI Playground — manual chat test + structured JSON test against your model | ✅ |
| SMTP Settings — Hostinger config, test connection, test email, test mode, kill switch | ✅ |
| Manual contact entry — add contacts without Excel (validation + duplicate flags) | ✅ |
| Research, email generation, approval, SMTP | Phase 3–5 (placeholders labelled by phase — no fake functionality) |

## Connect LM Studio (AI) — guided, in-app

The app has a built-in **AI Settings** screen (sidebar → AI Settings) that walks you through connecting LM Studio in 4 steps:

1. Open **LM Studio** on the same PC and load a chat model.
2. In LM Studio open the **Developer tab** (`</>` icon) → **Start Server** (default `http://localhost:1234`).
3. In JN MailPilot → **AI Settings** → click **Test connection**. It auto-detects loaded models and shows exactly what is wrong (with fix hints) if it can't reach LM Studio.
4. Pick a model → **Test model** → **Save settings**.

No cloud AI and no paid API key — everything runs on your machine. The Base URL defaults to `http://localhost:1234/v1`; `http://` and `/v1` are added automatically if you type them shortened.

## Configuration

Copy `.env.example` → `.env` and adjust. Key settings:

| Variable | Default | Notes |
|---|---|---|
| `LM_STUDIO_BASE_URL` | `http://localhost:1234/v1` | LM Studio OpenAI-compatible API |
| `LM_STUDIO_MODEL` | *(auto-detect)* | Leave blank to auto-detect from `/v1/models` |
| `SMTP_TEST_MODE` | `true` | **Keep true** until you explicitly authorise real sending |
| `SMTP_HOST` / `SMTP_PORT` | `smtp.hostinger.com` / `587` | STARTTLS |
| `MAX_UPLOAD_MB` | `10` | Upload size limit |

SMTP passwords will be stored in Windows Credential Manager (Phase 5), never in `.env` or code.

## Tests

```bash
cd backend
.venv/bin/python -m pytest tests/ -q        # Windows: .venv\Scripts\python -m pytest tests/ -q
```

17 tests cover the import engine (mapping variants, invalid emails, duplicates, empty
rows, persistence, row-number preservation, upload validation), the API (health,
overview, campaign CRUD, preview→confirm import), and security helpers (content
hashing, prompt-injection detection, external-content wrapping).

## Project structure

```
backend/app/        FastAPI app: api/ routers, models/, schemas/, services/ (excel_import)
backend/alembic/    Database migrations (SQLite now; PostgreSQL-portable models)
backend/tests/      pytest suite
frontend/src/       React + Vite + TypeScript + Tailwind; pages/, components/, api/
knowledge_base/     jasoda_nandan_knowledge.md — editable studio knowledge base
skills/jn-brand-design/  Brand skill: palette, typography, UI rules
data/               SQLite DB + uploads (git-ignored, created at runtime)
```

## Troubleshooting

| Problem | Fix |
|---|---|
| Dashboard shows "Backend unreachable" | Start the backend (`start.bat`, or uvicorn on port 8000). Check http://127.0.0.1:8000/api/health |
| `setup.bat` says Python/Node not found | Install Python 3.11+ and Node 20 LTS+, tick "Add to PATH", reopen the terminal |
| Port 8000 or 5173 already in use | Run `stop.bat`, or change `BACKEND_PORT`/`FRONTEND_PORT` in `.env` (and vite proxy target) |
| Excel upload rejected | Only .xlsx / .xls / .csv, max 10 MB. Try re-saving from Excel |
| Columns not auto-mapped | Use the mapping dropdowns in the preview; any header can be mapped manually |
| Import preview "not found" on confirm | Backend was restarted between preview and confirm — upload the file again |
| AI Settings says "Nothing is listening at http://localhost:1234/v1" | LM Studio isn't running or its server isn't started. Open LM Studio → Developer tab → Start Server. Check http://localhost:1234/v1/models in a browser. |
| Test connection says "no model is loaded" | In LM Studio's server tab, load a model from the picker, then test again. |
| Test connection says 404 / wrong path | The Base URL must end in `/v1` (e.g. `http://localhost:1234/v1`). The app fixes missing `http://` and `/v1` automatically — clear the field and re-enter `localhost:1234`. |
| Model test times out | The model is still loading in LM Studio, or the machine is busy. Wait, then retry; smaller models respond faster. |
| Setup fails on a fresh PC | Run `check-setup.bat` — it prints PASS/FAIL for Python, Node, dependencies, ports and LM Studio. |

## Security notes

- App binds to `127.0.0.1` only — not exposed to the network.
- No credentials in frontend code; no SMTP password in `.env` or the database.
- Excel content is treated purely as data (no formula/code execution).
- Approval enforcement (content-hash gate) is designed into the schema and arrives in Phase 5.
- Test mode is the default: no real email can be sent until explicitly enabled.
