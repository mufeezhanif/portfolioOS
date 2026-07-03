from sqlalchemy.ext.asyncio import AsyncSession

from app.services.ai import get_llm_router
from app.services.ai.tracing import log_llm_call


async def draft_crm_followup(db: AsyncSession, lead: dict) -> str:
    prompt = (
        "Draft a short, professional follow-up email for this lead. "
        "Reference their message and any context. 2-3 sentences."
    )
    messages = [
        {"role": "system", "content": prompt},
        {
            "role": "user",
            "content": (
                f"Name: {lead.get('name')}\n"
                f"Company: {lead.get('company')}\n"
                f"Persona: {lead.get('persona')}\n"
                f"Message: {lead.get('message')}\n"
                f"Meta: {lead.get('company_meta')}"
            ),
        },
    ]
    try:
        from app.services.ops.budget import assert_can_use_ai

        await assert_can_use_ai(db, admin_override=True)
        router = get_llm_router()
        result = await router.complete(
            messages, feature="crm.followup", model_tier="fast", max_tokens=300
        )
        await log_llm_call(db, feature="crm.followup", result=result)
        return result.content.strip()
    except Exception:
        return (
            f"Hi {lead.get('name', 'there')}, thanks for reaching out. "
            "I'd love to learn more about what you're building — happy to find time this week."
        )
