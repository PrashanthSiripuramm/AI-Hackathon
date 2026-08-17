import pytest
from httpx import AsyncClient, ASGITransport
from backend.main import app

@pytest.mark.asyncio
async def test_admin_login_success():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        payload = {"username": "admin", "password": "admin123"}
        response = await ac.post("/api/admin/login", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_admin_login_failure():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        payload = {"username": "admin", "password": "wrongpassword"}
        response = await ac.post("/api/admin/login", json=payload)
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_unauthorized_admin_endpoint_access():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/api/admin/registrations")
        assert response.status_code == 401
