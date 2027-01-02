"""JN MailPilot — FastAPI application entry point.

Run locally:
    uvicorn app.main:app --host 127.0.0.1 --port 8000
"""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api import ai_playground, ai_settings, campaigns, contacts, health, imports, knowledge_base, overview, settings_api, smtp_settings
from app.config import settings
from app.database import init_db

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("jn_mailpilot")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info("JN MailPilot backend started (v%s) — test mode: %s", __version__, settings.smtp_test_mode)
    yield


app = FastAPI(
    title="JN MailPilot",
    version=__version__,
    description="AI-powered business outreach platform for Jasoda Nandan Studio.",
    lifespan=lifespan,
)

# Local-only app: allow the Vite dev server origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        f"http://127.0.0.1:{settings.frontend_port}",
        f"http://localhost:{settings.frontend_port}",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(overview.router, prefix="/api")
app.include_router(campaigns.router, prefix="/api")
app.include_router(contacts.router, prefix="/api")
app.include_router(imports.router, prefix="/api")
app.include_router(knowledge_base.router, prefix="/api")
app.include_router(ai_settings.router, prefix="/api")
app.include_router(ai_playground.router, prefix="/api")
app.include_router(smtp_settings.router, prefix="/api")
app.include_router(settings_api.router, prefix="/api")


@app.get("/")
def root() -> dict:
    return {"name": "JN MailPilot", "version": __version__, "docs": "/docs"}
