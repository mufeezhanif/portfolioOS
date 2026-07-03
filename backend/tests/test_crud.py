import pytest
from httpx import AsyncClient

from tests.conftest import TEST_PASSWORD


async def _login(client: AsyncClient) -> str:
    res = await client.post("/api/auth/login", json={"password": TEST_PASSWORD})
    return res.json()["access_token"]


@pytest.mark.asyncio
async def test_admin_requires_auth(client: AsyncClient):
    res = await client.get("/api/admin/projects")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_project_crud(client: AsyncClient):
    token = await _login(client)
    headers = {"Authorization": f"Bearer {token}"}

    create = await client.post(
        "/api/admin/projects",
        headers=headers,
        json={
            "name": "Test Project",
            "slug": "test-project",
            "summary": "A test",
            "stack": ["Python"],
            "status": "active",
        },
    )
    assert create.status_code == 201
    project_id = create.json()["id"]

    get_one = await client.get(f"/api/admin/projects/{project_id}", headers=headers)
    assert get_one.status_code == 200
    assert get_one.json()["slug"] == "test-project"

    update = await client.patch(
        f"/api/admin/projects/{project_id}",
        headers=headers,
        json={"summary": "Updated summary"},
    )
    assert update.status_code == 200
    assert update.json()["summary"] == "Updated summary"

    delete = await client.delete(f"/api/admin/projects/{project_id}", headers=headers)
    assert delete.status_code == 204


@pytest.mark.asyncio
async def test_draft_not_in_public_site(client: AsyncClient):
    token = await _login(client)
    headers = {"Authorization": f"Bearer {token}"}

    project = await client.post(
        "/api/admin/projects",
        headers=headers,
        json={"name": "Draft Proj", "slug": "draft-proj", "status": "active"},
    )
    project_id = project.json()["id"]

    await client.post(
        "/api/admin/case-studies",
        headers=headers,
        json={
            "project_id": project_id,
            "markdown": "secret draft",
            "status": "draft",
        },
    )

    published = await client.post(
        "/api/admin/blog-posts",
        headers=headers,
        json={
            "title": "Live Post",
            "slug": "live-post",
            "status": "published",
        },
    )
    assert published.status_code == 201

    draft_post = await client.post(
        "/api/admin/blog-posts",
        headers=headers,
        json={
            "title": "Draft Post",
            "slug": "draft-post",
            "status": "draft",
        },
    )
    assert draft_post.status_code == 201

    public = await client.get("/api/public/site")
    assert public.status_code == 200
    data = public.json()

    assert len(data["case_studies"]) == 0
    assert all(p["slug"] != "draft-post" for p in data["blog_posts"])
    assert any(p["slug"] == "live-post" for p in data["blog_posts"])


@pytest.mark.asyncio
async def test_site_settings_update(client: AsyncClient):
    token = await _login(client)
    headers = {"Authorization": f"Bearer {token}"}

    res = await client.patch(
        "/api/admin/site-settings",
        headers=headers,
        json={"settings": {"hero": {"headline": "Hello"}}},
    )
    assert res.status_code == 200
    assert res.json()["settings"]["hero"]["headline"] == "Hello"

    public = await client.get("/api/public/site")
    assert public.json()["settings"]["hero"]["headline"] == "Hello"


@pytest.mark.asyncio
async def test_dashboard_stats(client: AsyncClient):
    token = await _login(client)
    headers = {"Authorization": f"Bearer {token}"}

    res = await client.get("/api/admin/dashboard/stats", headers=headers)
    assert res.status_code == 200
    assert "projects_count" in res.json()
