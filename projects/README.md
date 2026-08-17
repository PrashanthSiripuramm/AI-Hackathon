# Innovate AI Hackathon Platform & Grounded AI Chatbot

A production-quality, responsive, and visually stunning hackathon registration platform and RAG-based AI assistant built strictly around the official **Innovate AI Hackathon Official Rulebook & Participant Handbook (Version 1.0)**.

---

## 🌟 Key Features

1. **Rulebook-Grounded AI Chatbot**:
   - Semantic retrieval over official Rulebook sections with exact citation badges.
   - Strict anti-hallucination thresholding (returns clear fallback directing user to Help Desk if ungrounded).
   - Dynamic suggested questions generated from the Rulebook.
   - Prompt injection defense against manipulation or system prompt leakage.
2. **Modern Dynamic Web Platform**:
   - Futuristic dark space theme with neon indigo/cyan accents, glassmorphic panels, and smooth animations.
   - Hero section with live snapshot stats, timeline, problem tracks, and judging rubric breakdown.
   - Dedicated searchable and filterable **Rules & Regulations** catalog.
3. **Robust Team Registration System**:
   - Dynamic multi-member registration form supporting **2 to 4 members** per Section 2.2 of the Rulebook.
   - Strict frontend and backend validation (minimum age 17, duplicate team name check, duplicate email & phone prevention).
   - Generates a unique `TEAM-XXXXXX` ID upon registration with confirmation modal.
4. **Secure Admin Dashboard**:
   - JWT-authenticated login for event organizers.
   - Real-time statistics dashboard (total teams, total participants, track popularity, dietary breakdown).
   - Searchable team rosters with modal detail inspection.
   - One-click CSV export of all participant records.

---

## 🏗️ Tech Stack & Architecture

- **Frontend**: HTML5, Vanilla CSS3 (Custom Design Tokens, Glassmorphic UI), Modern Modular JavaScript.
- **Backend**: Python 3.10+, FastAPI, Pydantic v2 schemas, `uvicorn` ASGI server.
- **Database**: SQLite3 with `aiosqlite` async connection pool.
- **Authentication**: JWT (JSON Web Tokens) with `passlib` bcrypt password hashing.
- **AI RAG Engine**: Term-Vector Semantic Search with Cosine Similarity, strict Rulebook section grounding, and citation badges.
- **Testing**: Pytest & `httpx` async test suite.

---

## 🚀 Getting Started & Installation

### Prerequisites
- Python 3.10 or higher installed.

### 1. Clone & Set Up Environment
```bash
# Set up virtual environment
python -m venv venv

# Activate on Windows PowerShell:
.\venv\Scripts\Activate.ps1

# Install required dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

Default credentials configured:
- **Admin Username**: `admin`
- **Admin Password**: `adminpassword123`
- **Port**: `8000`

---

## 🖥️ Running the Application

### Start Backend API & Frontend Server
Launch FastAPI using Uvicorn:
```bash
python -m uvicorn backend.main:app --reload --port 8000
```

Once running, access the application in your browser:
- **Home Platform**: [http://127.0.0.1:8000/static/index.html](http://127.0.0.1:8000/static/index.html)
- **Rules & Regulations**: [http://127.0.0.1:8000/static/rules.html](http://127.0.0.1:8000/static/rules.html)
- **Team Registration**: [http://127.0.0.1:8000/static/register.html](http://127.0.0.1:8000/static/register.html)
- **Admin Dashboard**: [http://127.0.0.1:8000/static/admin.html](http://127.0.0.1:8000/static/admin.html)
- **Interactive OpenAPI Documentation**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 🧪 Running Automated Tests

Run the complete test suite:
```bash
pytest tests/ -v
```

Tests cover:
- Team registration validation (team size 2-4, age >= 17, duplicate email/phone prevention).
- Admin authentication and JWT token security.
- Chatbot accuracy, RAG source citations, fallback thresholding, and prompt injection defense.

---

## 📖 Rulebook Ingestion & Grounding

The knowledge base is generated directly from `docs/rulebook-knowledge-base.md`. If the event organizers publish an updated Rulebook PDF:
1. Update `docs/rulebook-knowledge-base.md` with the new content.
2. Update the chunk definitions in `backend/services/chatbot_service.py`.
3. Restart the FastAPI server.

---

## 🔒 Security Practices
- Server-side validation prevents corrupt/malicious registrations.
- Admin dashboard routes are protected via JWT bearer tokens.
- SQL injection prevention using parametrized SQLite queries (`aiosqlite`).
- CORS configured for secure cross-origin requests.
- Sensitive credentials loaded via environment variables (`.env`).
