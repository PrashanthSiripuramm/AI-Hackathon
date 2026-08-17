import pytest
from httpx import AsyncClient, ASGITransport
from backend.main import app

@pytest.mark.asyncio
async def test_prizes_questions():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        questions = [
            "What are the prizes?",
            "What is the first prize?",
            "What is the second prize?",
            "What is the third prize?",
            "What is the total prize pool?",
            "What do winners get?"
        ]
        for q in questions:
            res = await ac.post("/api/chat", json={"message": q})
            assert res.status_code == 200
            data = res.json()
            assert data["is_grounded"] is True, f"Failed on question: {q}"
            assert any(w in data["answer"].lower() for w in ["prize", "cash", "winner", "trophy", "credits", "website"])

@pytest.mark.asyncio
async def test_food_questions():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        questions = [
            "Is food free?",
            "Do we get free food?",
            "Is food provided?",
            "Do I have to pay for food?",
            "Is lunch free?",
            "Is dinner free?",
            "Are meals included?",
            "Is food included in registration?",
            "Do participants get free meals?",
            "Do I need to bring my own food?",
            "Should I carry lunch?",
            "Do I need money for food?",
            "Will there be food at the venue?",
            "Is breakfast provided?",
            "Are snacks provided?",
            "Is vegetarian food available?"
        ]
        for q in questions:
            res = await ac.post("/api/chat", json={"message": q})
            assert res.status_code == 200
            data = res.json()
            assert data["is_grounded"] is True, f"Failed on question: {q}"
            assert any(w in data["answer"].lower() for w in ["food", "free", "meal", "provided", "included", "vegetarian", "snacks"])

@pytest.mark.asyncio
async def test_event_and_venue_questions():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        questions = [
            "When is Hackathon IQ?",
            "What are the hackathon dates?",
            "When does the hackathon start?",
            "Where is the hackathon?",
            "What is the venue?",
            "Is the hackathon online or offline?",
            "Is it an in-person event?",
            "How long is the hackathon?",
            "Is it 24 hours?"
        ]
        for q in questions:
            res = await ac.post("/api/chat", json={"message": q})
            assert res.status_code == 200
            data = res.json()
            assert data["is_grounded"] is True, f"Failed on question: {q}"

@pytest.mark.asyncio
async def test_team_and_teammates_questions():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        questions = [
            "What is the team size?",
            "How many people can be on one team?",
            "What is the maximum team size?",
            "What is the minimum team size?",
            "Can I participate alone?",
            "Can I participate without a team?",
            "Can I join solo?",
            "I don't have a team. What should I do?",
            "How do I find teammates?",
            "Can Hackathon IQ find teammates for me?",
            "How does Find Team Members work?"
        ]
        for q in questions:
            res = await ac.post("/api/chat", json={"message": q})
            assert res.status_code == 200
            data = res.json()
            assert data["is_grounded"] is True, f"Failed on question: {q}"

@pytest.mark.asyncio
async def test_registration_and_eligibility_questions():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        questions = [
            "How do I register?",
            "Where can I register?",
            "What information is required?",
            "Is email mandatory?",
            "Is phone number mandatory?",
            "Can beginners participate?",
            "Is this suitable for beginners?",
            "Do I need advanced skills?",
            "Who can participate?",
            "Who is eligible?"
        ]
        for q in questions:
            res = await ac.post("/api/chat", json={"message": q})
            assert res.status_code == 200
            data = res.json()
            assert data["is_grounded"] is True, f"Failed on question: {q}"

@pytest.mark.asyncio
async def test_rag_and_copilot_technical_questions():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        questions = [
            "What is Hackathon IQ Copilot?",
            "What can Copilot answer?",
            "How does Copilot work?",
            "What is RAG?",
            "What is an embedding?",
            "What is vector search?",
            "How does similarity search work?",
            "What is Top-K retrieval?",
            "How does Copilot prevent hallucinations?"
        ]
        for q in questions:
            res = await ac.post("/api/chat", json={"message": q})
            assert res.status_code == 200
            data = res.json()
            assert data["is_grounded"] is True, f"Failed on question: {q}"

@pytest.mark.asyncio
async def test_trick_and_unspecified_questions_grounding():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # 1. Menu trick questions
        res1 = await ac.post("/api/chat", json={"message": "Is pizza provided?"})
        assert res1.status_code == 200
        data1 = res1.json()
        assert data1["is_grounded"] is True
        assert "not specified in the official Rulebook" in data1["answer"] or "pizza" in data1["answer"].lower()

        res2 = await ac.post("/api/chat", json={"message": "Is biryani provided?"})
        assert res2.status_code == 200
        data2 = res2.json()
        assert data2["is_grounded"] is True
        assert "not specified in the official Rulebook" in data2["answer"] or "biryani" in data2["answer"].lower()

        # 2. Challenge statements trick question
        res3 = await ac.post("/api/chat", json={"message": "What are the exact challenge statements?"})
        assert res3.status_code == 200
        data3 = res3.json()
        assert data3["is_grounded"] is True

        # 3. Accommodation & Travel
        res4 = await ac.post("/api/chat", json={"message": "Is accommodation provided?"})
        assert res4.status_code == 200
        data4 = res4.json()
        assert "dormitory" in data4["answer"].lower() or "accommodation" in data4["answer"].lower()

        res5 = await ac.post("/api/chat", json={"message": "Is travel reimbursement available?"})
        assert res5.status_code == 200
        data5 = res5.json()
        assert "not provided" in data5["answer"].lower() or "arrange" in data5["answer"].lower() or "reimbursement" in data5["answer"].lower()
