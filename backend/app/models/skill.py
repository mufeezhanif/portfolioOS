import uuid

from sqlalchemy import Boolean, ForeignKey, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import EvidenceType, SkillCategory


class Skill(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "skills"

    name: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    category: Mapped[SkillCategory] = mapped_column(String(32), nullable=False)
    is_public: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    evidence: Mapped[list["SkillEvidence"]] = relationship(
        back_populates="skill", cascade="all, delete-orphan"
    )


class SkillEvidence(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "skill_evidence"

    skill_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True
    )
    evidence_type: Mapped[EvidenceType] = mapped_column(String(32), nullable=False)
    ref_url: Mapped[str | None] = mapped_column(String(512))
    ref_label: Mapped[str | None] = mapped_column(String(255))
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("projects.id", ondelete="SET NULL"), index=True
    )

    skill: Mapped["Skill"] = relationship(back_populates="evidence")
