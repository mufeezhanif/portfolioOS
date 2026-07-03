import pytest
from httpx import AsyncClient

from tests.conftest import TEST_PASSWORD


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient):
    response = await client.post("/api/auth/login", json={"password": "wrong"})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_credentials"


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    response = await client.post("/api/auth/login", json={"password": TEST_PASSWORD})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "refresh_token" in response.cookies


@pytest.mark.asyncio
async def test_refresh_rotates_token(client: AsyncClient):
    login = await client.post("/api/auth/login", json={"password": TEST_PASSWORD})
    old_refresh = login.cookies.get("refresh_token")
    assert old_refresh

    refresh = await client.post("/api/auth/refresh", cookies={"refresh_token": old_refresh})
    assert refresh.status_code == 200
    new_refresh = refresh.cookies.get("refresh_token")
    assert new_refresh
    assert new_refresh != old_refresh


@pytest.mark.asyncio
async def test_refresh_reuse_revokes_family(client: AsyncClient):
    login = await client.post("/api/auth/login", json={"password": TEST_PASSWORD})
    old_refresh = login.cookies.get("refresh_token")

    first_refresh = await client.post("/api/auth/refresh", cookies={"refresh_token": old_refresh})
    assert first_refresh.status_code == 200
    new_refresh = first_refresh.cookies.get("refresh_token")

    # Reusing the old (rotated) token should revoke the family
    reuse = await client.post("/api/auth/refresh", cookies={"refresh_token": old_refresh})
    assert reuse.status_code == 401
    assert reuse.json()["error"]["code"] == "token_reuse"

    # New token from the family should also be invalid now
    after_revoke = await client.post("/api/auth/refresh", cookies={"refresh_token": new_refresh})
    assert after_revoke.status_code == 401


@pytest.mark.asyncio
async def test_logout_revokes_session(client: AsyncClient):
    login = await client.post("/api/auth/login", json={"password": TEST_PASSWORD})
    access_token = login.json()["access_token"]
    refresh = login.cookies.get("refresh_token")

    logout = await client.post(
        "/api/auth/logout",
        headers={"Authorization": f"Bearer {access_token}"},
        cookies={"refresh_token": refresh},
    )
    assert logout.status_code == 200

    after_logout = await client.post("/api/auth/refresh", cookies={"refresh_token": refresh})
    assert after_logout.status_code == 401


@pytest.mark.asyncio
async def test_login_rate_limit(client: AsyncClient):
    for _ in range(5):
        await client.post("/api/auth/login", json={"password": "wrong"})

    sixth = await client.post("/api/auth/login", json={"password": "wrong"})
    assert sixth.status_code == 429


@pytest.mark.asyncio
async def test_protected_route_requires_token(client: AsyncClient):
    response = await client.get("/api/auth/me")
    assert response.status_code == 401
