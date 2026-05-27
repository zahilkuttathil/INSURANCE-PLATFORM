"""Phase 4 audit and hot-path indexes.

Revision ID: 002_phase4_audit_indexes
Revises: 001_initial_schema
"""
from __future__ import annotations
from alembic import op

revision = "002_phase4_audit_indexes"
down_revision = "001_initial_schema"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_index("ix_audit_logs_actor", "audit_logs", ["actor"])
    op.create_index("ix_audit_logs_resource", "audit_logs", ["resource_type", "resource_id"])
    op.create_index("ix_audit_logs_created_at", "audit_logs", [op.text("created_at DESC")])
    op.create_index("ix_claims_created_at_desc", "claims", [op.text("created_at DESC")])
    op.create_index("ix_claims_pending_partial", "claims", ["status"], postgresql_where=op.text("status='pending'"))
    op.execute("CREATE INDEX IF NOT EXISTS ix_audit_logs_after_gin ON audit_logs USING GIN (after)")

def downgrade() -> None:
    op.drop_index("ix_audit_logs_after_gin", table_name="audit_logs")
    op.drop_index("ix_claims_pending_partial", table_name="claims")
    op.drop_index("ix_claims_created_at_desc", table_name="claims")
    op.drop_index("ix_audit_logs_created_at", table_name="audit_logs")
    op.drop_index("ix_audit_logs_resource", table_name="audit_logs")
    op.drop_index("ix_audit_logs_actor", table_name="audit_logs")
