import io
import uuid

import pytest

pytestmark = pytest.mark.asyncio


async def test_health(client):
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["database"] == "connected"


async def test_register_validation(client):
    r = await client.post("/api/v1/auth/register", json={"username": "ab", "password": "longenough"})
    assert r.status_code == 422
    r = await client.post("/api/v1/auth/register", json={"username": "valid_user", "password": "short"})
    assert r.status_code == 422
    r = await client.post("/api/v1/auth/register", json={"username": "valid_user", "password": "x" * 73})
    assert r.status_code == 422


async def test_register_login_and_duplicate(client, auth):
    await auth(client, "bob")
    r = await client.post("/api/v1/auth/register", json={"username": "bob", "password": "another-password"})
    assert r.status_code == 400
    r = await client.post("/api/v1/auth/token", json={"username": "bob", "password": "wrong-password"})
    assert r.status_code == 401


async def test_protected_routes_require_token(client):
    assert (await client.get("/api/v1/projects")).status_code == 401
    r = await client.get("/api/v1/projects", headers={"Authorization": "Bearer not-a-jwt"})
    assert r.status_code == 401


async def test_admin_routes_reject_authors(client, auth):
    headers = await auth(client, "carol")
    assert (await client.get("/api/v1/admin/users", headers=headers)).status_code == 403


async def test_projects_are_isolated_between_users(client, auth):
    alice = await auth(client, "alice")
    mallory = await auth(client, "mallory")

    r = await client.post("/api/v1/projects", json={"name": "Alice's book"}, headers=alice)
    assert r.status_code == 200, r.text
    project_id = r.json()["id"]

    r = await client.post(
        f"/api/v1/projects/{project_id}/chapters",
        json={"title": "Chapter 1", "content": "secret draft"},
        headers=alice,
    )
    assert r.status_code == 200, r.text
    chapter_id = r.json()["id"]

    # Mallory cannot see or touch Alice's project or chapter.
    assert (await client.get("/api/v1/projects", headers=mallory)).json() == []
    assert (await client.get(f"/api/v1/projects/{project_id}", headers=mallory)).status_code == 404
    chapter_url = f"/api/v1/projects/{project_id}/chapters/{chapter_id}"
    assert (await client.get(chapter_url, headers=mallory)).status_code == 404
    assert (await client.put(chapter_url, json={"content": "pwned"}, headers=mallory)).status_code == 404
    assert (await client.delete(chapter_url, headers=mallory)).status_code == 404

    # Alice still has her chapter, unchanged.
    r = await client.get(chapter_url, headers=alice)
    assert r.status_code == 200
    assert r.json()["content"] == "secret draft"


async def test_upload_rejects_unsupported_type(client, auth):
    headers = await auth(client, "dave")
    project_id = (await client.post("/api/v1/projects", json={"name": "B"}, headers=headers)).json()["id"]
    r = await client.post(
        f"/api/v1/projects/{project_id}/upload",
        files={"file": ("evil.exe", io.BytesIO(b"MZ..."), "application/octet-stream")},
        headers=headers,
    )
    assert r.status_code == 400


async def test_unknown_project_is_404(client, auth):
    headers = await auth(client, "erin")
    r = await client.get(f"/api/v1/projects/{uuid.uuid4()}", headers=headers)
    assert r.status_code == 404
