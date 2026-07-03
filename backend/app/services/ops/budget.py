from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models import LlmCall

settings = get_settings()


@dataclass
class BudgetStatus:
    monthly_spend_usd: float
    budget_usd: float
    percent_used: float
    level: str  # ok | warning | degraded
    degraded: bool


async def get_monthly_spend(db: AsyncSession) -> float:
    month_start = datetime.now(UTC).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    total = await db.scalar(
        select(func.coalesce(func.sum(LlmCall.cost_usd), 0.0)).where(
            LlmCall.created_at >= month_start
        )
    )
    return float(total or 0.0)


async def get_budget_status(db: AsyncSession) -> BudgetStatus:
    spend = await get_monthly_spend(db)
    budget = settings.AI_MONTHLY_BUDGET_USD
    percent = (spend / budget * 100) if budget > 0 else 100.0
    if percent >= 100:
        level = "degraded"
    elif percent >= 80:
        level = "warning"
    else:
        level = "ok"
    return BudgetStatus(
        monthly_spend_usd=round(spend, 4),
        budget_usd=budget,
        percent_used=round(percent, 2),
        level=level,
        degraded=level == "degraded",
    )


async def assert_can_use_ai(db: AsyncSession, *, admin_override: bool = False) -> None:
    status = await get_budget_status(db)
    if status.degraded and not admin_override:
        from app.services.ai.types import AIUnavailableError

        raise AIUnavailableError("monthly AI budget reached")
