import uuid

from sqlalchemy import JSON, ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import InterviewStatus


class InterviewSession(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "interview_sessions"

    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    transcript: Mapped[list | None] = mapped_column(JSON, default=list)
    extracted_facts: Mapped[dict | None] = mapped_column(JSON, default=dict)
    status: Mapped[InterviewStatus] = mapped_column(
        String(32), default=InterviewStatus.IN_PROGRESS, nullable=False
    )
