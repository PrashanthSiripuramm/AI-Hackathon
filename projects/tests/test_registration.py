import pytest
from httpx import AsyncClient, ASGITransport
from backend.main import app

@pytest.mark.asyncio
async def test_valid_team_registration():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        payload = {
            "team_name": "Test Alpha Squad",
            "track": "Healthcare AI",
            "idea_abstract": "AI powered medical image analysis for rural clinics",
            "members": [
                {
                    "full_name": "Alice Johnson",
                    "email": "alice@testuniv.edu",
                    "phone": "+12345678901",
                    "institution": "Tech Institute",
                    "year_of_study": "3rd Year",
                    "dietary_preference": "Vegetarian",
                    "tshirt_size": "M",
                    "age": 20,
                    "is_leader": True
                },
                {
                    "full_name": "Bob Smith",
                    "email": "bob@testuniv.edu",
                    "phone": "+12345678902",
                    "institution": "Tech Institute",
                    "year_of_study": "3rd Year",
                    "dietary_preference": "None",
                    "tshirt_size": "L",
                    "age": 21,
                    "is_leader": False
                }
            ]
        }
        response = await ac.post("/api/register", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "success"
        assert "TEAM-" in data["team_id"]
        assert data["member_count"] == 2

@pytest.mark.asyncio
async def test_invalid_team_size_solo():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        payload = {
            "team_name": "Solo Coder",
            "track": "FinTech AI",
            "members": [
                {
                    "full_name": "Charlie Solo",
                    "email": "charlie@test.edu",
                    "phone": "+12345678903",
                    "institution": "Univ",
                    "year_of_study": "1st Year",
                    "dietary_preference": "None",
                    "tshirt_size": "S",
                    "age": 19,
                    "is_leader": True
                }
            ]
        }
        response = await ac.post("/api/register", json=payload)
        assert response.status_code in [400, 422]

@pytest.mark.asyncio
async def test_underage_member_rejection():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        payload = {
            "team_name": "Junior Devs",
            "track": "Climate & Sustainability",
            "members": [
                {
                    "full_name": "Dave Young",
                    "email": "dave@test.edu",
                    "phone": "+12345678904",
                    "institution": "High School",
                    "year_of_study": "1st Year",
                    "dietary_preference": "None",
                    "tshirt_size": "S",
                    "age": 15,  # Underage (<17)
                    "is_leader": True
                },
                {
                    "full_name": "Eve Peer",
                    "email": "eve@test.edu",
                    "phone": "+12345678905",
                    "institution": "Univ",
                    "year_of_study": "1st Year",
                    "dietary_preference": "None",
                    "tshirt_size": "M",
                    "age": 18,
                    "is_leader": False
                }
            ]
        }
        response = await ac.post("/api/register", json=payload)
        assert response.status_code in [400, 422]
