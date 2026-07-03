import uuid
from datetime import date as DateType
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import (
    AchievementKind,
    ContentStatus,
    EvidenceType,
    ExperienceKind,
    ProjectStatus,
    SkillCategory,
)


class ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# --- Projects ---


class ProjectBase(BaseModel):
    name: str
    slug: str
    github_url: str | None = None
    summary: str | None = None
    description_md: str | None = None
    stack: list[str] = Field(default_factory=list)
    status: ProjectStatus = ProjectStatus.ACTIVE
    stars: int = 0
    forks: int = 0
    last_commit_at: datetime | None = None
    is_featured: bool = False
    sort_order: int = 0
    demo_url: str | None = None
    demo_healthy: bool = True


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: str | None = None
    slug: str | None = None
    github_url: str | None = None
    summary: str | None = None
    description_md: str | None = None
    stack: list[str] | None = None
    status: ProjectStatus | None = None
    stars: int | None = None
    forks: int | None = None
    last_commit_at: datetime | None = None
    is_featured: bool | None = None
    sort_order: int | None = None
    demo_url: str | None = None
    demo_healthy: bool | None = None


class ProjectOut(ProjectBase, ORMBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


# --- Case Studies ---


class CaseStudyBase(BaseModel):
    project_id: uuid.UUID
    markdown: str | None = None
    structured_json: dict = Field(default_factory=dict)
    status: ContentStatus = ContentStatus.DRAFT
    version: int = 1
    published_at: datetime | None = None


class CaseStudyCreate(CaseStudyBase):
    pass


class CaseStudyUpdate(BaseModel):
    project_id: uuid.UUID | None = None
    markdown: str | None = None
    structured_json: dict | None = None
    status: ContentStatus | None = None
    version: int | None = None
    published_at: datetime | None = None


class CaseStudyOut(CaseStudyBase, ORMBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


# --- Blog Posts ---


class BlogPostBase(BaseModel):
    case_study_id: uuid.UUID | None = None
    title: str
    slug: str
    markdown: str | None = None
    excerpt: str | None = None
    status: ContentStatus = ContentStatus.DRAFT
    published_at: datetime | None = None
    reading_minutes: int | None = None


class BlogPostCreate(BlogPostBase):
    pass


class BlogPostUpdate(BaseModel):
    case_study_id: uuid.UUID | None = None
    title: str | None = None
    slug: str | None = None
    markdown: str | None = None
    excerpt: str | None = None
    status: ContentStatus | None = None
    published_at: datetime | None = None
    reading_minutes: int | None = None


class BlogPostOut(BlogPostBase, ORMBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


# --- Skills ---


class SkillBase(BaseModel):
    name: str
    category: SkillCategory
    is_public: bool = True
    sort_order: int = 0


class SkillCreate(SkillBase):
    pass


class SkillUpdate(BaseModel):
    name: str | None = None
    category: SkillCategory | None = None
    is_public: bool | None = None
    sort_order: int | None = None


class SkillOut(SkillBase, ORMBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class SkillEvidenceBase(BaseModel):
    skill_id: uuid.UUID
    evidence_type: EvidenceType
    ref_url: str | None = None
    ref_label: str | None = None
    project_id: uuid.UUID | None = None


class SkillEvidenceCreate(SkillEvidenceBase):
    pass


class SkillEvidenceUpdate(BaseModel):
    evidence_type: EvidenceType | None = None
    ref_url: str | None = None
    ref_label: str | None = None
    project_id: uuid.UUID | None = None


class SkillEvidenceOut(SkillEvidenceBase, ORMBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


# --- Experience ---


class ExperienceBase(BaseModel):
    role: str
    org: str
    start_date: DateType
    end_date: DateType | None = None
    bullets: list[str] = Field(default_factory=list)
    kind: ExperienceKind = ExperienceKind.PROFESSIONAL


class ExperienceCreate(ExperienceBase):
    pass


class ExperienceUpdate(BaseModel):
    role: str | None = None
    org: str | None = None
    start_date: DateType | None = None
    end_date: DateType | None = None
    bullets: list[str] | None = None
    kind: ExperienceKind | None = None


class ExperienceOut(ExperienceBase, ORMBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


# --- Achievements ---


class AchievementBase(BaseModel):
    title: str
    event: str | None = None
    date: DateType | None = None
    description: str | None = None
    link: str | None = None
    kind: AchievementKind = AchievementKind.HACKATHON


class AchievementCreate(AchievementBase):
    pass


class AchievementUpdate(BaseModel):
    title: str | None = None
    event: str | None = None
    date: DateType | None = None
    description: str | None = None
    link: str | None = None
    kind: AchievementKind | None = None


class AchievementOut(AchievementBase, ORMBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


# --- FAQ ---


class FaqBase(BaseModel):
    question: str
    answer_md: str
    sort_order: int = 0


class FaqCreate(FaqBase):
    pass


class FaqUpdate(BaseModel):
    question: str | None = None
    answer_md: str | None = None
    sort_order: int | None = None


class FaqOut(FaqBase, ORMBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


# --- Services ---


class ServiceBase(BaseModel):
    title: str
    description_md: str
    sort_order: int = 0


class ServiceCreate(ServiceBase):
    pass


class ServiceUpdate(BaseModel):
    title: str | None = None
    description_md: str | None = None
    sort_order: int | None = None


class ServiceOut(ServiceBase, ORMBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


# --- Site Settings ---


class SiteSettingsOut(ORMBase):
    id: int
    settings: dict
    created_at: datetime
    updated_at: datetime


class SiteSettingsUpdate(BaseModel):
    settings: dict


# --- Prompts ---


class PromptBase(BaseModel):
    key: str
    version: int = 1
    content: str
    is_active: bool = False


class PromptCreate(PromptBase):
    pass


class PromptUpdate(BaseModel):
    content: str | None = None
    is_active: bool | None = None


class PromptOut(PromptBase, ORMBase):
    id: uuid.UUID
    created_at: datetime
