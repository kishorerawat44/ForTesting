"""Initial schema: campaigns, contacts, research, drafts, send logs, memory, settings, jobs.

Revision ID: 0001_initial
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "campaigns",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("objective", sa.Text()),
        sa.Column("target_industry", sa.String(255)),
        sa.Column("selected_services", sa.Text()),
        sa.Column("email_tone", sa.String(50)),
        sa.Column("additional_instructions", sa.Text()),
        sa.Column("desired_length", sa.String(50)),
        sa.Column("status", sa.String(50), nullable=False, server_default="draft"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_campaigns_name", "campaigns", ["name"])
    op.create_index("ix_campaigns_status", "campaigns", ["status"])

    op.create_table(
        "contacts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("campaign_id", sa.Integer(), sa.ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False),
        sa.Column("source_row", sa.Integer(), nullable=False),
        sa.Column("company_name", sa.String(255)),
        sa.Column("email", sa.String(320)),
        sa.Column("website", sa.String(500)),
        sa.Column("industry", sa.String(255)),
        sa.Column("contact_person", sa.String(255)),
        sa.Column("country", sa.String(255)),
        sa.Column("additional_info", sa.Text()),
        sa.Column("email_valid", sa.Boolean(), nullable=False, server_default="0"),
        sa.Column("issues", sa.Text()),
        sa.Column("is_duplicate_email", sa.Boolean(), nullable=False, server_default="0"),
        sa.Column("is_duplicate_company", sa.Boolean(), nullable=False, server_default="0"),
        sa.Column("is_selected", sa.Boolean(), nullable=False, server_default="1"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_contacts_campaign_id", "contacts", ["campaign_id"])
    op.create_index("ix_contacts_company_name", "contacts", ["company_name"])
    op.create_index("ix_contacts_email", "contacts", ["email"])

    op.create_table(
        "research_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("contact_id", sa.Integer(), sa.ForeignKey("contacts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("company_name", sa.String(255)),
        sa.Column("website", sa.String(500)),
        sa.Column("industry", sa.String(255)),
        sa.Column("business_description", sa.Text()),
        sa.Column("products_services", sa.Text()),
        sa.Column("findings", sa.Text()),
        sa.Column("opportunities", sa.Text()),
        sa.Column("recommended_services", sa.JSON()),
        sa.Column("relevance_score", sa.Integer()),
        sa.Column("relevance_reasoning", sa.Text()),
        sa.Column("first_service", sa.String(100)),
        sa.Column("sources", sa.JSON()),
        sa.Column("research_status", sa.String(50), nullable=False, server_default="pending"),
        sa.Column("error_message", sa.Text()),
        sa.Column("researched_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_research_profiles_contact_id", "research_profiles", ["contact_id"], unique=True)
    op.create_index("ix_research_profiles_research_status", "research_profiles", ["research_status"])

    op.create_table(
        "email_drafts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("contact_id", sa.Integer(), sa.ForeignKey("contacts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("campaign_id", sa.Integer(), sa.ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False),
        sa.Column("subject", sa.Text()),
        sa.Column("body_text", sa.Text()),
        sa.Column("body_html", sa.Text()),
        sa.Column("services", sa.JSON()),
        sa.Column("personalisation_explanation", sa.Text()),
        sa.Column("research_refs", sa.JSON()),
        sa.Column("quality_score", sa.Integer()),
        sa.Column("quality_notes", sa.Text()),
        sa.Column("quality_passed", sa.Boolean()),
        sa.Column("status", sa.String(50), nullable=False, server_default="draft"),
        sa.Column("content_hash", sa.String(64)),
        sa.Column("approved_hash", sa.String(64)),
        sa.Column("approved_at", sa.DateTime(timezone=True)),
        sa.Column("approved_by", sa.String(255)),
        sa.Column("is_edited", sa.Boolean(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_email_drafts_contact_id", "email_drafts", ["contact_id"])
    op.create_index("ix_email_drafts_campaign_id", "email_drafts", ["campaign_id"])
    op.create_index("ix_email_drafts_status", "email_drafts", ["status"])

    op.create_table(
        "send_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("draft_id", sa.Integer(), sa.ForeignKey("email_drafts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("attempt", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("status", sa.String(50), nullable=False, server_default="queued"),
        sa.Column("detail", sa.Text()),
        sa.Column("simulated", sa.Boolean(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_send_logs_draft_id", "send_logs", ["draft_id"])

    op.create_table(
        "contact_history",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("company_name", sa.String(255)),
        sa.Column("email", sa.String(320)),
        sa.Column("campaign_id", sa.Integer()),
        sa.Column("campaign_name", sa.String(255)),
        sa.Column("subject", sa.Text()),
        sa.Column("content_hash", sa.String(64)),
        sa.Column("sent_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_contact_history_company_name", "contact_history", ["company_name"])
    op.create_index("ix_contact_history_email", "contact_history", ["email"])
    op.create_index("ix_contact_history_campaign_id", "contact_history", ["campaign_id"])

    op.create_table(
        "suppression_list",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(320), nullable=False),
        sa.Column("reason", sa.String(255)),
        sa.Column("opted_out", sa.Boolean(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_suppression_list_email", "suppression_list", ["email"], unique=True)

    op.create_table(
        "settings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("key", sa.String(255), nullable=False),
        sa.Column("value", sa.JSON()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_settings_key", "settings", ["key"], unique=True)

    op.create_table(
        "jobs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("type", sa.String(50), nullable=False),
        sa.Column("payload", sa.JSON()),
        sa.Column("status", sa.String(50), nullable=False, server_default="pending"),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("max_attempts", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("last_error", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
    )
    op.create_index("ix_jobs_type", "jobs", ["type"])
    op.create_index("ix_jobs_status", "jobs", ["status"])


def downgrade() -> None:
    op.drop_table("jobs")
    op.drop_table("settings")
    op.drop_table("suppression_list")
    op.drop_table("contact_history")
    op.drop_table("send_logs")
    op.drop_table("email_drafts")
    op.drop_table("research_profiles")
    op.drop_table("contacts")
    op.drop_table("campaigns")
