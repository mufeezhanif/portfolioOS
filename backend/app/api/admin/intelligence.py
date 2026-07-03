from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_admin
from app.core.database import get_db
from app.models import Faq, Lead
from app.models.enums import ChunkSourceType, LeadStage
from app.models.ops import ContentGapCluster
from app.services.leads.crm import draft_crm_followup
from app.services.ops.analytics import analytics_summary
from app.services.ops.budget import get_budget_status
from app.services.ops.gap_miner import run_gap_miner
from app.services.ops.observability import observability_summary
from app.services.rag.ingest import ingest_document

router = APIRouter(tags=["admin-intelligence"], dependencies=[Depends(require_admin)])


def _not_found(entity: str) -> HTTPException:
    return HTTPException(
        404, detail={"error": {"code": "not_found", "message": f"{entity} not found"}}
    )


class LeadUpdate(BaseModel):
    stage: LeadStage | None = None
    notes: str | None = None
    next_action: str | None = None


class GapDraftRequest(BaseModel):
    draft_faq_answer: str | None = None


@router.get("/analytics")
async def get_analytics(days: int = Query(30, ge=1, le=90), db: AsyncSession = Depends(get_db)):
    return await analytics_summary(db, days=days)


@router.get("/observability")
async def get_observability(days: int = Query(30, ge=1, le=90), db: AsyncSession = Depends(get_db)):
    return await observability_summary(db, days=days)


@router.get("/ops/budget")
async def get_budget(db: AsyncSession = Depends(get_db)):
    status = await get_budget_status(db)
    return {
        "monthly_spend_usd": status.monthly_spend_usd,
        "budget_usd": status.budget_usd,
        "percent_used": status.percent_used,
        "level": status.level,
        "degraded": status.degraded,
    }


@router.get("/leads")
async def list_leads(db: AsyncSession = Depends(get_db)):
    leads = (await db.execute(select(Lead).order_by(Lead.created_at.desc()))).scalars().all()
    return [
        {
            "id": str(item.id),
            "name": item.name,
            "email": item.email,
            "message": item.message,
            "company": item.company,
            "company_meta": item.company_meta,
            "persona": item.persona,
            "stage": item.stage,
            "source": item.source,
            "is_hot": item.is_hot,
            "is_warm": item.is_warm,
            "notes": item.notes,
            "next_action": item.next_action,
            "conversation_id": str(item.conversation_id) if item.conversation_id else None,
            "created_at": item.created_at.isoformat(),
            "updated_at": item.updated_at.isoformat(),
        }
        for item in leads
    ]


@router.patch("/leads/{lead_id}")
async def update_lead(lead_id: UUID, body: LeadUpdate, db: AsyncSession = Depends(get_db)):
    lead = await db.get(Lead, lead_id)
    if not lead:
        raise _not_found("Lead")
    if body.stage is not None:
        lead.stage = body.stage
    if body.notes is not None:
        lead.notes = body.notes
    if body.next_action is not None:
        lead.next_action = body.next_action
    await db.flush()
    return {"status": "ok"}


@router.post("/leads/{lead_id}/draft-followup")
async def lead_draft_followup(lead_id: UUID, db: AsyncSession = Depends(get_db)):
    lead = await db.get(Lead, lead_id)
    if not lead:
        raise _not_found("Lead")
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
    return {"draft": draft}


@router.get("/gaps")
async def list_gaps(db: AsyncSession = Depends(get_db)):
    clusters = (
        await db.execute(
            select(ContentGapCluster)
            .where(ContentGapCluster.status != "resolved")
            .order_by(ContentGapCluster.occurrence_count.desc())
        )
    ).scalars().all()
    return [
        {
            "id": str(c.id),
            "representative_question": c.representative_question,
            "questions": c.questions,
            "occurrence_count": c.occurrence_count,
            "status": c.status,
            "draft_faq_answer": c.draft_faq_answer,
            "project_id": str(c.project_id) if c.project_id else None,
        }
        for c in clusters
    ]


@router.post("/gaps/{cluster_id}/draft-faq")
async def draft_gap_faq(cluster_id: UUID, db: AsyncSession = Depends(get_db)):
    cluster = await db.get(ContentGapCluster, cluster_id)
    if not cluster:
        raise _not_found("Cluster")

    from app.services.ai import get_llm_router
    from app.services.ai.tracing import log_llm_call
    from app.services.ops.budget import assert_can_use_ai

    await assert_can_use_ai(db, admin_override=True)
    router_ai = get_llm_router()
    result = await router_ai.complete(
        [
            {"role": "system", "content": "Draft a concise FAQ answer in markdown."},
            {"role": "user", "content": cluster.representative_question},
        ],
        feature="gap.faq_draft",
        model_tier="fast",
    )
    await log_llm_call(db, feature="gap.faq_draft", result=result)
    cluster.draft_faq_answer = result.content
    cluster.status = "draft"
    await db.flush()
    return {"draft_faq_answer": cluster.draft_faq_answer}


@router.post("/gaps/{cluster_id}/approve")
async def approve_gap_faq(
    cluster_id: UUID, body: GapDraftRequest, db: AsyncSession = Depends(get_db)
):
    cluster = await db.get(ContentGapCluster, cluster_id)
    if not cluster:
        raise _not_found("Cluster")
    answer = body.draft_faq_answer or cluster.draft_faq_answer
    if not answer:
        raise HTTPException(
            400, detail={"error": {"code": "no_draft", "message": "No draft answer"}}
        )

    faq = Faq(question=cluster.representative_question, answer_md=answer, sort_order=99)
    db.add(faq)
    await db.flush()
    await ingest_document(
        db,
        source_type=ChunkSourceType.FAQ,
        source_id=faq.id,
        markdown=f"## {faq.question}\n\n{faq.answer_md}",
    )
    cluster.status = "resolved"
    cluster.draft_faq_answer = answer
    await db.flush()
    return {"status": "ok", "faq_id": str(faq.id)}


@router.post("/gaps/run-miner")
async def trigger_gap_miner(db: AsyncSession = Depends(get_db)):
    created = await run_gap_miner(db)
    return {"clusters_created": created}
