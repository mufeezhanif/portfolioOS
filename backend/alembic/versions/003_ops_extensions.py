"""Add ops tables and lead CRM fields for prompt 06."""

import sqlalchemy as sa

from alembic import op

revision = "003_ops_extensions"
down_revision = "002_full_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("leads", sa.Column("notes", sa.Text(), nullable=True))
    op.add_column("leads", sa.Column("is_hot", sa.Boolean(), server_default="false", nullable=False))
    op.add_column("leads", sa.Column("is_warm", sa.Boolean(), server_default="false", nullable=False))
    op.add_column("leads", sa.Column("next_action", sa.Text(), nullable=True))

    op.create_table(
        "gap_questions",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("conversation_id", sa.Uuid(), sa.ForeignKey("chat_conversations.id", ondelete="SET NULL")),
        sa.Column("project_id", sa.Uuid(), sa.ForeignKey("projects.id", ondelete="SET NULL")),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index("ix_gap_questions_created", "gap_questions", ["created_at"])

    op.create_table(
        "content_gap_clusters",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("representative_question", sa.Text(), nullable=False),
        sa.Column("questions", sa.JSON(), server_default="[]", nullable=False),
        sa.Column("occurrence_count", sa.Integer(), server_default="1", nullable=False),
        sa.Column("status", sa.String(32), server_default="open", nullable=False),
        sa.Column("draft_faq_answer", sa.Text(), nullable=True),
        sa.Column("project_id", sa.Uuid(), sa.ForeignKey("projects.id", ondelete="SET NULL")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )

    op.create_table(
        "chat_answer_cache",
        sa.Column("question_hash", sa.String(64), primary_key=True),
        sa.Column("answer", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_table("chat_answer_cache")
    op.drop_table("content_gap_clusters")
    op.drop_index("ix_gap_questions_created", table_name="gap_questions")
    op.drop_table("gap_questions")
    op.drop_column("leads", "next_action")
    op.drop_column("leads", "is_warm")
    op.drop_column("leads", "is_hot")
    op.drop_column("leads", "notes")
