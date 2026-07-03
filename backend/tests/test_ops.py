import pytest
from httpx import AsyncClient

from app.core.config import get_settings


@pytest.mark.asyncio
async def test_budget_status_endpoint(client: AsyncClient):
    from tests.conftest import TEST_PASSWORD

    token = (
        await client.post("/api/auth/login", json={"password": TEST_PASSWORD})
    ).json()["access_token"]
    res = await client.get(
        "/api/admin/ops/budget",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert "budget_usd" in data
    assert "degraded" in data


@pytest.mark.asyncio
async def test_public_system_and_stats(client: AsyncClient):
    system = await client.get("/api/public/system")
    assert system.status_code == 200
    assert "chunks_indexed" in system.json()

    stats = await client.get("/api/public/stats")
    assert stats.status_code == 200
    assert "visitors_this_month" in stats.json()


@pytest.mark.asyncio
async def test_admin_analytics_endpoint(client: AsyncClient):
    from tests.conftest import TEST_PASSWORD

    token = (
        await client.post("/api/auth/login", json={"password": TEST_PASSWORD})
    ).json()["access_token"]
    res = await client.get(
        "/api/admin/analytics",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert "visitors_per_day" in res.json()


@pytest.mark.asyncio
async def test_budget_degraded_flag(client: AsyncClient, monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "AI_MONTHLY_BUDGET_USD", 0.0)
    from tests.conftest import TEST_PASSWORD

    token = (
        await client.post("/api/auth/login", json={"password": TEST_PASSWORD})
    ).json()["access_token"]
    res = await client.get(
        "/api/admin/ops/budget",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert res.json()["degraded"] is True
