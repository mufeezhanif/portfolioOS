from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import LlmCall


async def observability_summary(db: AsyncSession, days: int = 30) -> dict:
    since = datetime.now(UTC) - timedelta(days=days)

    cost_by_feature = (
        await db.execute(
            select(LlmCall.feature, func.sum(LlmCall.cost_usd), func.count())
            .where(LlmCall.created_at >= since)
            .group_by(LlmCall.feature)
            .order_by(func.sum(LlmCall.cost_usd).desc())
        )
    ).all()

    tokens_per_day = (
        await db.execute(
            select(
                func.date(LlmCall.created_at).label("day"),
                func.sum(LlmCall.tokens_in + LlmCall.tokens_out),
            )
            .where(LlmCall.created_at >= since)
            .group_by("day")
            .order_by("day")
        )
    ).all()

    latencies = (
        await db.execute(
            select(LlmCall.feature, LlmCall.latency_ms)
            .where(LlmCall.created_at >= since, LlmCall.latency_ms.isnot(None))
        )
    ).all()

    latency_by_feature: dict[str, list[int]] = {}
    for feature, ms in latencies:
        latency_by_feature.setdefault(feature, []).append(int(ms))

    def percentile(values: list[int], p: float) -> int:
        if not values:
            return 0
        sorted_v = sorted(values)
        idx = int(len(sorted_v) * p)
        return sorted_v[min(idx, len(sorted_v) - 1)]

    latency_stats = {
        f: {"p50": percentile(v, 0.5), "p95": percentile(v, 0.95)}
        for f, v in latency_by_feature.items()
    }

    fallback_count = await db.scalar(
        select(func.count()).select_from(LlmCall).where(
            LlmCall.created_at >= since, LlmCall.fallback_from.isnot(None)
        )
    )

    provider_mix = (
        await db.execute(
            select(LlmCall.provider, func.count())
            .where(LlmCall.created_at >= since)
            .group_by(LlmCall.provider)
        )
    ).all()

    error_count = await db.scalar(
        select(func.count()).select_from(LlmCall).where(
            LlmCall.created_at >= since, LlmCall.success.is_(False)
        )
    )
    total_calls = await db.scalar(
        select(func.count()).select_from(LlmCall).where(LlmCall.created_at >= since)
    )

    return {
        "cost_by_feature": [
            {"feature": r[0], "cost_usd": round(float(r[1] or 0), 4), "calls": int(r[2])}
            for r in cost_by_feature
        ],
        "tokens_per_day": [{"date": str(r.day), "tokens": int(r[1] or 0)} for r in tokens_per_day],
        "latency_by_feature": latency_stats,
        "fallback_count": int(fallback_count or 0),
        "provider_mix": {r[0]: int(r[1]) for r in provider_mix},
        "error_rate": round((error_count or 0) / max(total_calls or 1, 1) * 100, 2),
        "days": days,
    }
