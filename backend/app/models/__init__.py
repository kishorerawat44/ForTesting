"""SQLAlchemy ORM models.

Importing this package registers every model on the shared declarative Base.
"""
from app.models.campaign import Campaign
from app.models.contact import Contact
from app.models.research import ResearchProfile
from app.models.email_draft import EmailDraft
from app.models.send_log import SendLog
from app.models.memory import ContactHistory, SuppressionList
from app.models.settings_entry import SettingsEntry
from app.models.job import Job

__all__ = [
    "Campaign",
    "Contact",
    "ResearchProfile",
    "EmailDraft",
    "SendLog",
    "ContactHistory",
    "SuppressionList",
    "SettingsEntry",
    "Job",
]
