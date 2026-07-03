from pathlib import Path

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.limiter import limiter
from app.core.portfolio_config import load_portfolio_config
from app.models import BlogPost, CaseStudy, Lead, Project
from app.models.enums import ContentStatus, LeadStage
from app.services.public_site import load_public_site_payload, load_writing_feed

router = APIRouter(tags=["site"])

_TEMPLATES_DIR = Path(__file__).resolve().parents[3] / "site" / "templates"
templates = Jinja2Templates(directory=str(_TEMPLATES_DIR))


def _config_context() -> dict:
    cfg = load_portfolio_config()
    return {
        "site_name": cfg.site_name,
        "domain": cfg.domain,
        "footer_badge": cfg.footer_badge,
        "footer_badge_url": cfg.footer_badge_url,
    }


@router.get("/", response_class=HTMLResponse)
async def home(request: Request, db: AsyncSession = Depends(get_db)):
    payload = await load_public_site_payload(db)
    writing = await load_writing_feed(db)
    sent = request.query_params.get("sent") == "1"
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            **_config_context(),
            **payload,
            "writing": writing,
            "contact_sent": sent,
        },
    )


@router.get("/blog", response_class=HTMLResponse)
async def blog_index(request: Request, db: AsyncSession = Depends(get_db)):
    posts = (
        await db.execute(
            select(BlogPost)
            .where(BlogPost.status == ContentStatus.PUBLISHED)
            .order_by(BlogPost.published_at.desc().nullslast())
        )
    ).scalars().all()
    return templates.TemplateResponse(
        request,
        "blog.html",
        {**_config_context(), "posts": posts},
    )


@router.get("/blog/{slug}", response_class=HTMLResponse)
async def blog_post(request: Request, slug: str, db: AsyncSession = Depends(get_db)):
    post = (
        await db.execute(
            select(BlogPost).where(
                BlogPost.slug == slug,
                BlogPost.status == ContentStatus.PUBLISHED,
            )
        )
    ).scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return templates.TemplateResponse(
        request,
        "blog_post.html",
        {**_config_context(), "post": post},
    )


@router.get("/projects/{slug}", response_class=HTMLResponse)
async def project_page(request: Request, slug: str, db: AsyncSession = Depends(get_db)):
    project = (
        await db.execute(select(Project).where(Project.slug == slug))
    ).scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    case_study = (
        await db.execute(
            select(CaseStudy).where(
                CaseStudy.project_id == project.id,
                CaseStudy.status == ContentStatus.PUBLISHED,
            )
        )
    ).scalar_one_or_none()
    return templates.TemplateResponse(
        request,
        "project.html",
        {**_config_context(), "project": project, "case_study": case_study},
    )


@router.post("/contact")
@limiter.limit("5/minute")
async def contact_form(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    message: str = Form(...),
    budget: str = Form(""),
    website: str = Form(""),
    db: AsyncSession = Depends(get_db),
):
    if website:
        return RedirectResponse(url="/?sent=1#contact", status_code=303)

    lead = Lead(
        email=email.strip(),
        name=name.strip(),
        message=message.strip(),
        stage=LeadStage.NEW,
        source="contact_form",
        company_meta={"budget": budget.strip() or None},
    )
    db.add(lead)
    await db.flush()
    return RedirectResponse(url="/?sent=1#contact", status_code=303)


@router.get("/sitemap.xml", include_in_schema=False)
async def sitemap_html(db: AsyncSession = Depends(get_db)):
    """Redirect-style sitemap at site root (canonical URLs without /api prefix)."""
    from fastapi.responses import Response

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


@router.get("/robots.txt", include_in_schema=False)
async def robots_txt():
    from fastapi.responses import PlainTextResponse

    cfg = load_portfolio_config()
    base = f"https://{cfg.domain}"
    return PlainTextResponse(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")
