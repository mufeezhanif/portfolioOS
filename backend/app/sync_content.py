"""Replace portfolio DB content with data from mufeezhanif.dev.

Usage:
    uv run python -m app.sync_content
"""

import asyncio
from datetime import UTC, datetime

from sqlalchemy import delete, select

from app.content.portfolio_data import (
    ACHIEVEMENTS,
    BLOG_POSTS,
    CASE_STUDIES,
    EXPERIENCES,
    FAQS,
    PROJECTS,
    SERVICES,
    SITE_SETTINGS,
    SKILL_EVIDENCE,
    SKILLS,
)
from app.core.database import async_session_factory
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
    SkillEvidence,
)
from app.models.enums import ContentStatus, EvidenceType


async def sync() -> None:
    async with async_session_factory() as db:
        # Clear content tables (preserve prompts, auth, chat, leads)
        await db.execute(delete(SkillEvidence))
        await db.execute(delete(BlogPost))
        await db.execute(delete(CaseStudy))
        await db.execute(delete(Project))
        await db.execute(delete(Skill))
        await db.execute(delete(Experience))
        await db.execute(delete(Achievement))
        await db.execute(delete(Faq))
        await db.execute(delete(Service))

        settings_row = await db.scalar(select(SiteSettings).where(SiteSettings.id == 1))
        if settings_row:
            settings_row.settings = SITE_SETTINGS
        else:
            db.add(SiteSettings(id=1, settings=SITE_SETTINGS))

        project_models: list[Project] = []
        for data in PROJECTS:
            project_models.append(Project(**data))
        db.add_all(project_models)
        await db.flush()

        slug_to_id = {p.slug: p.id for p in project_models}

        now = datetime.now(UTC)
        for cs in CASE_STUDIES:
            project_id = slug_to_id.get(cs["project_slug"])
            if not project_id:
                continue
            db.add(
                CaseStudy(
                    project_id=project_id,
                    markdown=cs["markdown"],
                    structured_json=cs["structured_json"],
                    status=ContentStatus.PUBLISHED,
                    published_at=now,
                )
            )

        for post in BLOG_POSTS:
            db.add(
                BlogPost(
                    title=post["title"],
                    slug=post["slug"],
                    markdown=post["markdown"],
                    excerpt=post["excerpt"],
                    reading_minutes=post.get("reading_minutes"),
                    status=ContentStatus.PUBLISHED,
                    published_at=now,
                )
            )

        skill_models: list[Skill] = []
        for data in SKILLS:
            skill_models.append(Skill(**data))
        db.add_all(skill_models)
        await db.flush()

        name_to_skill_id = {s.name: s.id for s in skill_models}

        for ev in SKILL_EVIDENCE:
            skill_id = name_to_skill_id.get(ev["skill"])
            project_id = slug_to_id.get(ev["project_slug"])
            if skill_id and project_id:
                db.add(
                    SkillEvidence(
                        skill_id=skill_id,
                        evidence_type=EvidenceType.PROJECT,
                        ref_label=ev["ref_label"],
                        project_id=project_id,
                    )
                )

        evidenced = {ev["skill"] for ev in SKILL_EVIDENCE}
        for skill in skill_models:
            if skill.name in evidenced:
                continue
            db.add(
                SkillEvidence(
                    skill_id=skill.id,
                    evidence_type=EvidenceType.PROJECT,
                    ref_label="Production & academic projects",
                )
            )

        db.add_all([Service(**s) for s in SERVICES])
        db.add_all([Experience(**e) for e in EXPERIENCES])
        db.add_all([Achievement(**a) for a in ACHIEVEMENTS])
        db.add_all([Faq(**f) for f in FAQS])

        await db.commit()
        print(
            f"Sync complete: {len(project_models)} projects, {len(CASE_STUDIES)} case studies, "
            f"{len(BLOG_POSTS)} blog posts, {len(skill_models)} skills, {len(SERVICES)} services, "
            f"{len(EXPERIENCES)} experiences, {len(ACHIEVEMENTS)} achievements, {len(FAQS)} FAQs."
        )


def main() -> None:
    asyncio.run(sync())


if __name__ == "__main__":
    main()
