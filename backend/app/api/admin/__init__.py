from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.admin.intelligence import router as intelligence_router
from app.api.crud import make_crud_router
from app.api.deps import require_admin
from app.core.database import get_db
from app.models import (
    Achievement,
    BlogPost,
    CaseStudy,
    Experience,
    Faq,
    Project,
    Prompt,
    Service,
    SiteSettings,
    Skill,
    SkillEvidence,
)
from app.models.enums import ContentStatus
from app.schemas.content import (
    AchievementCreate,
    AchievementOut,
    AchievementUpdate,
    BlogPostCreate,
    BlogPostOut,
    BlogPostUpdate,
    CaseStudyCreate,
    CaseStudyOut,
    CaseStudyUpdate,
    ExperienceCreate,
    ExperienceOut,
    ExperienceUpdate,
    FaqCreate,
    FaqOut,
    FaqUpdate,
    ProjectCreate,
    ProjectOut,
    ProjectUpdate,
    PromptCreate,
    PromptOut,
    PromptUpdate,
    ServiceCreate,
    ServiceOut,
    ServiceUpdate,
    SiteSettingsOut,
    SiteSettingsUpdate,
    SkillCreate,
    SkillEvidenceCreate,
    SkillEvidenceOut,
    SkillEvidenceUpdate,
    SkillOut,
    SkillUpdate,
)
from app.schemas.public import DashboardStats

router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])

router.include_router(
    make_crud_router(
        prefix="/projects",
        model=Project,
        create_schema=ProjectCreate,
        update_schema=ProjectUpdate,
        out_schema=ProjectOut,
        search_fields=["name", "slug", "summary"],
        tag="admin-projects",
    )
)
router.include_router(
    make_crud_router(
        prefix="/case-studies",
        model=CaseStudy,
        create_schema=CaseStudyCreate,
        update_schema=CaseStudyUpdate,
        out_schema=CaseStudyOut,
        search_fields=["markdown"],
        tag="admin-case-studies",
    )
)
router.include_router(
    make_crud_router(
        prefix="/blog-posts",
        model=BlogPost,
        create_schema=BlogPostCreate,
        update_schema=BlogPostUpdate,
        out_schema=BlogPostOut,
        search_fields=["title", "slug", "excerpt"],
        tag="admin-blog-posts",
    )
)
router.include_router(
    make_crud_router(
        prefix="/skills",
        model=Skill,
        create_schema=SkillCreate,
        update_schema=SkillUpdate,
        out_schema=SkillOut,
        search_fields=["name", "category"],
        tag="admin-skills",
    )
)
router.include_router(
    make_crud_router(
        prefix="/skill-evidence",
        model=SkillEvidence,
        create_schema=SkillEvidenceCreate,
        update_schema=SkillEvidenceUpdate,
        out_schema=SkillEvidenceOut,
        search_fields=["ref_label", "ref_url"],
        tag="admin-skill-evidence",
    )
)
router.include_router(
    make_crud_router(
        prefix="/experiences",
        model=Experience,
        create_schema=ExperienceCreate,
        update_schema=ExperienceUpdate,
        out_schema=ExperienceOut,
        search_fields=["role", "org"],
        tag="admin-experiences",
    )
)
router.include_router(
    make_crud_router(
        prefix="/achievements",
        model=Achievement,
        create_schema=AchievementCreate,
        update_schema=AchievementUpdate,
        out_schema=AchievementOut,
        search_fields=["title", "event"],
        tag="admin-achievements",
    )
)
router.include_router(
    make_crud_router(
        prefix="/faqs",
        model=Faq,
        create_schema=FaqCreate,
        update_schema=FaqUpdate,
        out_schema=FaqOut,
        search_fields=["question", "answer_md"],
        tag="admin-faqs",
    )
)
router.include_router(
    make_crud_router(
        prefix="/services",
        model=Service,
        create_schema=ServiceCreate,
        update_schema=ServiceUpdate,
        out_schema=ServiceOut,
        search_fields=["title", "description_md"],
        tag="admin-services",
    )
)
router.include_router(
    make_crud_router(
        prefix="/prompts",
        model=Prompt,
        create_schema=PromptCreate,
        update_schema=PromptUpdate,
        out_schema=PromptOut,
        search_fields=["key", "content"],
        tag="admin-prompts",
    )
)


@router.get("/site-settings", response_model=SiteSettingsOut)
async def get_site_settings(db: AsyncSession = Depends(get_db)):
    row = await db.get(SiteSettings, 1)
    if not row:
        row = SiteSettings(id=1, settings={})
        db.add(row)
        await db.flush()
        await db.refresh(row)
    return row


@router.patch("/site-settings", response_model=SiteSettingsOut)
async def update_site_settings(body: SiteSettingsUpdate, db: AsyncSession = Depends(get_db)):
    row = await db.get(SiteSettings, 1)
    if not row:
        row = SiteSettings(id=1, settings=body.settings)
        db.add(row)
    else:
        row.settings = body.settings
    await db.flush()
    await db.refresh(row)
    return row


@router.post("/rag/reindex")
async def rag_reindex(db: AsyncSession = Depends(get_db)):
    from app.services.rag.ingest import reindex_all

    counts = await reindex_all(db)
    return {"status": "ok", "counts": counts}


@router.get("/dashboard/stats", response_model=DashboardStats)
async def dashboard_stats(db: AsyncSession = Depends(get_db)):
    projects = await db.scalar(select(func.count()).select_from(Project))
    published_posts = await db.scalar(
        select(func.count())
        .select_from(BlogPost)
        .where(BlogPost.status == ContentStatus.PUBLISHED)
    )
    draft_case_studies = await db.scalar(
        select(func.count())
        .select_from(CaseStudy)
        .where(CaseStudy.status == ContentStatus.DRAFT)
    )
    return DashboardStats(
        projects_count=projects or 0,
        published_posts_count=published_posts or 0,
        draft_case_studies_count=draft_case_studies or 0,
    )


router.include_router(intelligence_router)
