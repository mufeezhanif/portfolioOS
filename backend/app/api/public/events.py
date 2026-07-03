import hashlib
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.limiter import limiter
from app.models import AnalyticsEvent

router = APIRouter(tags=["public-events"])
settings = get_settings()


class AnalyticsEventIn(BaseModel):
    session_id: str = Field(min_length=8, max_length=128)
    event_type: str = Field(max_length=64)
    path: str | None = None
    referrer: str | None = None
    duration_ms: int | None = None
    persona: str | None = None
    metadata: dict = Field(default_factory=dict)


class AnalyticsBatch(BaseModel):
    events: list[AnalyticsEventIn] = Field(max_length=50)


def _hash_session(session_id: str) -> str:
    return hashlib.sha256(f"{settings.ANALYTICS_SALT}:{session_id}".encode()).hexdigest()


@router.post("/events", status_code=202)
@limiter.limit("60/minute")
async def ingest_events(
    request: Request,
    body: AnalyticsBatch,
    db: AsyncSession = Depends(get_db),
):
    for ev in body.events:
        meta = dict(ev.metadata)
        if ev.persona:
            meta["persona"] = ev.persona
        db.add(
            AnalyticsEvent(
                session_hash=_hash_session(ev.session_id),
                event_type=ev.event_type,
                path=ev.path,
                referrer=ev.referrer,
                duration_ms=ev.duration_ms,
                metadata_=meta,
                created_at=datetime.now(UTC),
            )
        )
    await db.flush()
    return {"accepted": len(body.events)}
