from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models import AnalyticsEvent, BlogPost, CaseStudy, ChatMessage, Lead, Project
from app.models.enums import ContentStatus, LeadStage
from app.services.discord.notifications import send_discord_message
from app.services.ops.budget import get_monthly_spend

settings = get_settings()


async def build_daily_digest(db: AsyncSession) -> str:
    today = datetime.now(UTC).date()
    yesterday = datetime.now(UTC) - timedelta(days=1)

    visitors = await db.scalar(
        select(func.count())
        .select_from(AnalyticsEvent)
        .where(AnalyticsEvent.event_type == "pageview", AnalyticsEvent.created_at >= yesterday)
    )

    top_project = (
        await db.execute(
            select(AnalyticsEvent.path, func.count())
            .where(
                AnalyticsEvent.path.like("/projects/%"),
                AnalyticsEvent.created_at >= yesterday,
            )
            .group_by(AnalyticsEvent.path)
            .order_by(func.count().desc())
            .limit(1)
        )
    ).first()

    conversations = await db.scalar(
        select(func.count()).select_from(ChatMessage).where(ChatMessage.created_at >= yesterday)
    )
    low_conf = await db.scalar(
        select(func.count())
        .select_from(ChatMessage)
        .where(ChatMessage.created_at >= yesterday, ChatMessage.confidence < 0.5)
    )

    leads_by_stage = (
        await db.execute(select(Lead.stage, func.count()).group_by(Lead.stage))
    ).all()

    stale_cutoff = datetime.now(UTC) - timedelta(days=4)
    stale = await db.scalar(
        select(func.count())
        .select_from(Lead)
        .where(
            Lead.stage.in_([LeadStage.NEW, LeadStage.REPLIED]),
            Lead.updated_at < stale_cutoff,
        )
    )

    spend = await get_monthly_spend(db)

    top_line = (
        f"Top project page: {top_project[0] if top_project else '—'} "
        f"({top_project[1] if top_project else 0} views)"
    )
    lines = [
        f"**Daily digest — {today}**",
        f"Visitors (24h): {visitors or 0}",
        top_line,
        f"Chat messages: {conversations or 0} (low confidence: {low_conf or 0})",
        "Leads by stage: " + ", ".join(f"{s}: {c}" for s, c in leads_by_stage),
        f"Stale leads (>4d): {stale or 0}",
        f"LLM spend today (month total): ${spend:.2f}",
    ]
    return "\n".join(lines)


async def post_daily_digest(db: AsyncSession) -> None:
    body = await build_daily_digest(db)
    await send_discord_message(content=body)


async def generate_blog_from_project(db: AsyncSession, project_name: str) -> str | None:
    project = (
        await db.execute(select(Project).where(Project.name.ilike(f"%{project_name}%")))
    ).scalar_one_or_none()
    if not project:
        return None

    case_study = (
        await db.execute(
            select(CaseStudy).where(
                CaseStudy.project_id == project.id,
                CaseStudy.status == ContentStatus.PUBLISHED,
            )
        )
    ).scalar_one_or_none()
    if not case_study or not case_study.markdown:
        return None

    from app.services.ai import get_llm_router
    from app.services.ai.tracing import log_llm_call

    router = get_llm_router()
    messages = [
        {
            "role": "system",
            "content": "Turn this case study into a blog post draft with title and markdown body.",
        },
        {"role": "user", "content": case_study.markdown[:8000]},
    ]
    result = await router.complete(
        messages, feature="blog.generate", model_tier="fast", max_tokens=2000
    )
    await log_llm_call(db, feature="blog.generate", result=result)

    slug = f"{project.slug}-blog-{datetime.now(UTC).strftime('%Y%m')}"
    post = BlogPost(
        title=f"{project.name}: Engineering Deep-Dive",
        slug=slug,
        markdown=result.content,
        excerpt=project.summary,
        status=ContentStatus.DRAFT,
        case_study_id=case_study.id,
    )
    db.add(post)
    await db.flush()
    return f"/admin/blog-posts (draft: {slug})"
