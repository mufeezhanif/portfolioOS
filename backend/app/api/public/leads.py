from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.limiter import limiter
from app.models import Lead
from app.models.enums import LeadStage
from app.services.discord.notifications import alert_new_lead
from app.services.leads.crm import draft_crm_followup
from app.services.ops.chat_cache import enrich_email_domain

router = APIRouter(tags=["public-leads"])


class LeadCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    message: str = Field(min_length=1, max_length=5000)
    company: str | None = None
    budget: str | None = None
    inquiry_type: str | None = None
    persona: str | None = None
    website: str | None = None  # honeypot — must be empty


async def _process_new_lead(db: AsyncSession, lead: Lead) -> None:
    enrichment = await enrich_email_domain(lead.email)
    meta = dict(lead.company_meta or {})
    meta["enrichment"] = enrichment
    if not lead.company and enrichment.get("company"):
        lead.company = enrichment["company"]
    lead.company_meta = meta

    draft = await draft_crm_followup(
        db,
        {
            "name": lead.name,
            "company": lead.company,
            "persona": lead.persona,
            "message": lead.message,
            "company_meta": lead.company_meta,
        },
    )
    lead.next_action = draft
    await db.flush()

    await alert_new_lead(
        {
            "name": lead.name,
            "email": lead.email,
            "message": lead.message,
            "persona": lead.persona,
            "is_hot": lead.is_hot,
        },
        draft_reply=draft,
    )


@router.post("/leads", status_code=201)
@limiter.limit("5/minute")
async def create_lead(
    request: Request,
    body: LeadCreate,
    db: AsyncSession = Depends(get_db),
):
    if body.website:
        return {"status": "ok"}

    lead = Lead(
        email=body.email,
        name=body.name,
        message=body.message,
        company=body.company,
        persona=body.persona,
        stage=LeadStage.NEW,
        source="contact_form",
        company_meta={"budget": body.budget, "inquiry_type": body.inquiry_type},
    )
    db.add(lead)
    await db.flush()
    await _process_new_lead(db, lead)
    return {"status": "ok", "id": str(lead.id)}
