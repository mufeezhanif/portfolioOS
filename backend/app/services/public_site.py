"""Shared loaders for public site data (JSON API and HTML pages)."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import (
    Achievement,
    BlogPost,
    CaseStudy,
    Experience,
    Faq,
    Project,
    Service,
    SiteSettings,
    Skill,
)
from app.models.enums import ContentStatus
from app.schemas.content import SkillEvidenceOut
from app.schemas.public import PublicSkillOut


async def load_site_settings(db: AsyncSession) -> dict:
    row = await db.get(SiteSettings, 1)
    return row.settings if row else {}


async def load_writing_feed(db: AsyncSession) -> list[dict]:
    settings = await load_site_settings(db)
    return list(settings.get("writing_feed", []))


async def load_public_site_payload(db: AsyncSession) -> dict:
    settings = await load_site_settings(db)

    projects = (
        await db.execute(select(Project).order_by(Project.sort_order, Project.name))
    ).scalars().all()

    case_studies = (
        await db.execute(select(CaseStudy).where(CaseStudy.status == ContentStatus.PUBLISHED))
    ).scalars().all()

    blog_posts = (
        await db.execute(select(BlogPost).where(BlogPost.status == ContentStatus.PUBLISHED))
    ).scalars().all()

    skills_result = await db.execute(
        select(Skill)
        .where(Skill.is_public.is_(True))
        .options(selectinload(Skill.evidence))
        .order_by(Skill.sort_order, Skill.name)
    )
    skills_raw = skills_result.scalars().all()
    skills: list[PublicSkillOut] = []
    for skill in skills_raw:
        evidence = [SkillEvidenceOut.model_validate(e) for e in skill.evidence]
        if not evidence:
            continue
        skills.append(
            PublicSkillOut.model_validate(skill).model_copy(update={"evidence": evidence})
        )

    experiences = (
        await db.execute(select(Experience).order_by(Experience.start_date.desc()))
    ).scalars().all()
    achievements = (
        await db.execute(select(Achievement).order_by(Achievement.date.desc().nullslast()))
    ).scalars().all()
    faqs = (await db.execute(select(Faq).order_by(Faq.sort_order))).scalars().all()
    services = (await db.execute(select(Service).order_by(Service.sort_order))).scalars().all()

    return {
        "settings": settings,
        "projects": projects,
        "case_studies": case_studies,
        "blog_posts": blog_posts,
        "skills": skills,
        "experiences": experiences,
        "achievements": achievements,
        "faqs": faqs,
        "services": services,
    }
