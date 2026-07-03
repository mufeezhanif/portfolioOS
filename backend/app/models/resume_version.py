from datetime import UTC, datetime

from sqlalchemy import JSON, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDPrimaryKeyMixin


class ResumeVersion(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "resume_versions"

    role_type: Mapped[str] = mapped_column(String(64), nullable=False)
    jd_text: Mapped[str | None] = mapped_column(Text)
    generated_json: Mapped[dict | None] = mapped_column(JSON, default=dict)
    pdf_path: Mapped[str | None] = mapped_column(String(512))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
