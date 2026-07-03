from pydantic import BaseModel, Field

from app.schemas.content import (
    AchievementOut,
    BlogPostOut,
    CaseStudyOut,
    ExperienceOut,
    FaqOut,
    ProjectOut,
    ServiceOut,
    SkillEvidenceOut,
    SkillOut,
)


class PublicProjectOut(ProjectOut):
    pass


class PublicCaseStudyOut(CaseStudyOut):
    pass


class PublicBlogPostOut(BlogPostOut):
    pass


class PublicSkillOut(SkillOut):
    evidence: list[SkillEvidenceOut] = Field(default_factory=list)


class WritingArticle(BaseModel):
    title: str
    link: str
    excerpt: str = ""
    published_at: str = ""


class PublicSiteResponse(BaseModel):
    settings: dict = Field(default_factory=dict)
    projects: list[PublicProjectOut] = Field(default_factory=list)
    case_studies: list[PublicCaseStudyOut] = Field(default_factory=list)
    blog_posts: list[PublicBlogPostOut] = Field(default_factory=list)
    skills: list[PublicSkillOut] = Field(default_factory=list)
    experiences: list[ExperienceOut] = Field(default_factory=list)
    achievements: list[AchievementOut] = Field(default_factory=list)
    faqs: list[FaqOut] = Field(default_factory=list)
    services: list[ServiceOut] = Field(default_factory=list)


class ProjectDetailResponse(BaseModel):
    project: PublicProjectOut
    case_study: PublicCaseStudyOut | None = None


class DashboardStats(BaseModel):
    projects_count: int
    published_posts_count: int
    draft_case_studies_count: int


class PublicConfigResponse(BaseModel):
    site_name: str
    domain: str
    accent_color: str
    footer_badge: bool
    footer_badge_url: str
    features: dict
