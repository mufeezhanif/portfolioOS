from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import LlmCall
from app.services.ai.pricing import estimate_cost
from app.services.ai.types import CompletionResult


async def log_llm_call(
    db: AsyncSession,
    *,
    feature: str,
    result: CompletionResult,
    success: bool = True,
    error: str | None = None,
    cache_hit: bool = False,
) -> None:
    cost = estimate_cost(result.provider, result.model, result.tokens_in, result.tokens_out)
    db.add(
        LlmCall(
            feature=feature,
            provider=result.provider,
            model=result.model,
            tokens_in=result.tokens_in,
            tokens_out=result.tokens_out,
            cost_usd=cost,
            latency_ms=result.latency_ms,
            fallback_from=result.fallback_from,
            cache_hit=cache_hit,
            success=success,
            error=error,
            created_at=datetime.now(UTC),
        )
    )
