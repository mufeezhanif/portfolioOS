from collections import Counter
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AnalyticsEvent


async def analytics_summary(db: AsyncSession, days: int = 30) -> dict:
    since = datetime.now(UTC) - timedelta(days=days)

    pageviews = (
        await db.execute(
            select(AnalyticsEvent)
            .where(AnalyticsEvent.event_type == "pageview", AnalyticsEvent.created_at >= since)
        )
    ).scalars().all()

    visitors_by_day: Counter[str] = Counter()
    pages: Counter[str] = Counter()
    for ev in pageviews:
        day = ev.created_at.date().isoformat()
        visitors_by_day[day] += 1
        if ev.path:
            pages[ev.path] += 1

    clicks = (
        await db.execute(
            select(AnalyticsEvent)
            .where(AnalyticsEvent.event_type == "click", AnalyticsEvent.created_at >= since)
        )
    ).scalars().all()
    click_counts: Counter[str] = Counter()
    for ev in clicks:
        target = (ev.metadata_ or {}).get("target", "other")
        click_counts[str(target)] += 1

    all_events = (
        await db.execute(select(AnalyticsEvent).where(AnalyticsEvent.created_at >= since))
    ).scalars().all()
    personas: Counter[str] = Counter()
    sections: Counter[str] = Counter()
    durations: list[int] = []
    for ev in all_events:
        meta = ev.metadata_ or {}
        if meta.get("persona"):
            personas[str(meta["persona"])] += 1
        if ev.event_type == "section_view" and meta.get("section"):
            sections[str(meta["section"])] += 1
        if ev.event_type == "time_on_page" and ev.duration_ms:
            durations.append(ev.duration_ms)

    return {
        "visitors_per_day": [
            {"date": d, "count": c} for d, c in sorted(visitors_by_day.items())
        ],
        "top_pages": [{"path": p, "count": c} for p, c in pages.most_common(10)],
        "click_counts": dict(click_counts),
        "persona_breakdown": dict(personas),
        "section_funnel": [{"section": s, "views": c} for s, c in sections.most_common()],
        "avg_time_on_page_ms": int(sum(durations) / len(durations)) if durations else 0,
        "days": days,
    }
