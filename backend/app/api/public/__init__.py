from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import PlainTextResponse
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.portfolio_config import load_portfolio_config
from app.models import BlogPost, CaseStudy, ChatConversation, Chunk, LlmCall, Project
from app.models.enums import ContentStatus
from app.schemas.public import (
    ProjectDetailResponse,
    PublicBlogPostOut,
    PublicConfigResponse,
    PublicSiteResponse,
    WritingArticle,
)
from app.services.ops.budget import get_monthly_spend
from app.services.public_site import load_public_site_payload, load_writing_feed

from . import chat, events, leads

router = APIRouter(prefix="/api/public", tags=["public"])
router.include_router(leads.router)
router.include_router(events.router)
router.include_router(chat.router)

settings = get_settings()
_stats_cache: dict | None = None
_stats_cached_at: datetime | None = None


@router.get("/config", response_model=PublicConfigResponse)
async def get_public_config():
    cfg = load_portfolio_config()
    return PublicConfigResponse(
        site_name=cfg.site_name,
        domain=cfg.domain,
        accent_color=cfg.accent_color,
        footer_badge=cfg.footer_badge,
        footer_badge_url=cfg.footer_badge_url,
        features=cfg.features.model_dump(),
    )


@router.get("/telemetry")
async def get_telemetry(db: AsyncSession = Depends(get_db)) -> dict:
    """Live system numbers that drive the 3D scene and telemetry strip."""
    month_start = datetime.now(UTC).replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    async def _safe_scalar(stmt, default=0):
        try:
            return (await db.scalar(stmt)) or default
        except Exception:
            return default

    chunks = await _safe_scalar(select(func.count()).select_from(Chunk))
    conversations = await _safe_scalar(select(func.count()).select_from(ChatConversation))
    llm_calls = await _safe_scalar(select(func.count()).select_from(LlmCall))
    tokens_month = await _safe_scalar(
        select(func.coalesce(func.sum(LlmCall.tokens_in + LlmCall.tokens_out), 0)).where(
            LlmCall.created_at >= month_start
        )
    )
    avg_latency = await _safe_scalar(
        select(func.coalesce(func.avg(LlmCall.latency_ms), 0)).where(
            LlmCall.created_at >= month_start
        )
    )
    projects = await _safe_scalar(select(func.count()).select_from(Project))

    return {
        "chunks_indexed": int(chunks),
        "conversations": int(conversations),
        "llm_calls": int(llm_calls),
        "tokens_this_month": int(tokens_month),
        "avg_latency_ms": int(avg_latency),
        "projects": int(projects),
        "deploy_sha": settings.DEPLOY_SHA,
        "version": settings.APP_VERSION,
        "ai_chain": settings.ai_fallback_chain_list,
    }


@router.get("/site", response_model=PublicSiteResponse)
async def get_public_site(db: AsyncSession = Depends(get_db)):
    payload = await load_public_site_payload(db)
    return PublicSiteResponse(**payload)


@router.get("/projects/{slug}", response_model=ProjectDetailResponse)
async def get_project(slug: str, db: AsyncSession = Depends(get_db)):
    project = (
        await db.execute(select(Project).where(Project.slug == slug))
    ).scalar_one_or_none()
    if not project:
        raise HTTPException(404, detail={"error": {"code": "not_found", "message": "Project not found"}})
    case_study = (
        await db.execute(
            select(CaseStudy).where(
                CaseStudy.project_id == project.id,
                CaseStudy.status == ContentStatus.PUBLISHED,
            )
        )
    ).scalar_one_or_none()
    return ProjectDetailResponse(project=project, case_study=case_study)


@router.get("/blog", response_model=list[PublicBlogPostOut])
async def list_blog_posts(db: AsyncSession = Depends(get_db)):
    posts = (
        await db.execute(
            select(BlogPost)
            .where(BlogPost.status == ContentStatus.PUBLISHED)
            .order_by(BlogPost.published_at.desc().nullslast())
        )
    ).scalars().all()
    return posts


@router.get("/blog/{slug}", response_model=PublicBlogPostOut)
async def get_blog_post(slug: str, db: AsyncSession = Depends(get_db)):
    post = (
        await db.execute(
            select(BlogPost).where(BlogPost.slug == slug, BlogPost.status == ContentStatus.PUBLISHED)
        )
    ).scalar_one_or_none()
    if not post:
        raise HTTPException(404, detail={"error": {"code": "not_found", "message": "Post not found"}})
    return post


@router.get("/writing", response_model=list[WritingArticle])
async def get_writing(db: AsyncSession = Depends(get_db)):
    feed = await load_writing_feed(db)
    return [WritingArticle.model_validate(a) for a in feed]


@router.get("/system")
async def get_system_status(db: AsyncSession = Depends(get_db)) -> dict:
    """Meta status page data — live system numbers, no PII."""
    month_start = datetime.now(UTC).replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    async def _safe_scalar(stmt, default=0):
        try:
            return (await db.scalar(stmt)) or default
        except Exception:
            return default

    latencies = []
    try:
        latencies = (
            await db.execute(
                select(LlmCall.latency_ms)
                .where(LlmCall.feature == "chat", LlmCall.created_at >= month_start)
                .order_by(LlmCall.latency_ms)
            )
        ).scalars().all()
    except Exception:
        pass
    p95 = latencies[int(len(latencies) * 0.95)] if latencies else 0

    chunks = await _safe_scalar(select(func.count()).select_from(Chunk))
    conversations = await _safe_scalar(select(func.count()).select_from(ChatConversation))
    spend = await get_monthly_spend(db)

    return {
        "chunks_indexed": int(chunks),
        "conversations_served": int(conversations),
        "tokens_month_usd": round(spend, 4),
        "p95_chat_latency_ms": int(p95 or 0),
        "deploy_sha": settings.DEPLOY_SHA,
        "version": settings.APP_VERSION,
        "ai_chain": settings.ai_fallback_chain_list,
        "uptime_note": "API health at /api/health",
    }


@router.get("/stats")
async def get_public_stats(db: AsyncSession = Depends(get_db)) -> dict:
    """Transparency dashboard — cached 5 minutes, no PII."""
    global _stats_cache, _stats_cached_at
    now = datetime.now(UTC)
    if _stats_cache and _stats_cached_at and (now - _stats_cached_at) < timedelta(minutes=5):
        return _stats_cache

    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    from app.models import AnalyticsEvent

    visitors = await db.scalar(
        select(func.count(func.distinct(AnalyticsEvent.session_hash))).where(
            AnalyticsEvent.event_type == "pageview",
            AnalyticsEvent.created_at >= month_start,
        )
    )
    answered = await db.scalar(
        select(func.count())
        .select_from(ChatConversation)
        .where(ChatConversation.started_at >= month_start)
    )
    top_projects = (
        await db.execute(
            select(Project.name, Project.slug)
            .where(Project.is_featured.is_(True))
            .order_by(Project.sort_order)
            .limit(5)
        )
    ).all()
    spend = await get_monthly_spend(db)
    cfg = load_portfolio_config()

    _stats_cache = {
        "visitors_this_month": int(visitors or 0),
        "chat_conversations_this_month": int(answered or 0),
        "top_projects": [{"name": n, "slug": s} for n, s in top_projects],
        "llm_spend_usd": round(spend, 2),
        "infra_cost_usd_manual": 12.0,
        "cached_at": now.isoformat(),
        "site_name": cfg.site_name,
    }
    _stats_cached_at = now
    return _stats_cache


@router.get("/sitemap.xml", response_class=Response)
async def sitemap(db: AsyncSession = Depends(get_db)):
    cfg = load_portfolio_config()
    base = f"https://{cfg.domain}"
    projects = (await db.execute(select(Project))).scalars().all()
    posts = (
        await db.execute(select(BlogPost).where(BlogPost.status == ContentStatus.PUBLISHED))
    ).scalars().all()
    urls = [f"{base}/", f"{base}/blog"]
    urls += [f"{base}/projects/{p.slug}" for p in projects]
    urls += [f"{base}/blog/{p.slug}" for p in posts]
    body = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    body += "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls)
    body += "</urlset>"
    return Response(content=body, media_type="application/xml")


@router.get("/robots.txt", response_class=PlainTextResponse)
async def robots():
    cfg = load_portfolio_config()
    return f"User-agent: *\nAllow: /\nSitemap: https://{cfg.domain}/api/public/sitemap.xml\n"
