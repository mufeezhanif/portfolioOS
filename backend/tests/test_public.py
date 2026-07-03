import pytest
from httpx import AsyncClient
from sqlalchemy import func, select

from app.models import AnalyticsEvent, Lead


@pytest.mark.asyncio
async def test_lead_honeypot_silently_dropped(client: AsyncClient, db_session):
    before = await db_session.scalar(select(func.count()).select_from(Lead))

    res = await client.post(
        "/api/public/leads",
        json={
            "name": "Bot",
            "email": "bot@example.com",
            "message": "spam",
            "website": "http://spam.test",
        },
    )
    assert res.status_code == 201
    assert res.json()["status"] == "ok"

    after = await db_session.scalar(select(func.count()).select_from(Lead))
    assert after == before


@pytest.mark.asyncio
async def test_lead_creates_row(client: AsyncClient, db_session):
    res = await client.post(
        "/api/public/leads",
        json={
            "name": "Jane Doe",
            "email": "jane@example.com",
            "message": "Interested in collaborating on a backend project.",
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert data["status"] == "ok"
    assert "id" in data

    lead = (
        await db_session.execute(select(Lead).where(Lead.email == "jane@example.com"))
    ).scalar_one_or_none()
    assert lead is not None
    assert lead.name == "Jane Doe"


@pytest.mark.asyncio
async def test_events_ingest_hashed_session(client: AsyncClient, db_session):
    res = await client.post(
        "/api/public/events",
        json={
            "events": [
                {
                    "session_id": "test-session-uuid-1234",
                    "event_type": "pageview",
                    "path": "/",
                    "metadata": {"title": "Home"},
                }
            ]
        },
    )
    assert res.status_code == 202
    assert res.json()["accepted"] == 1

    events = (await db_session.execute(select(AnalyticsEvent))).scalars().all()
    assert len(events) >= 1
    assert events[-1].session_hash != "test-session-uuid-1234"
    assert len(events[-1].session_hash) == 64
