import random
import string
import aiosqlite
from fastapi import APIRouter, Depends, HTTPException, status
from backend.database.db import get_db
from backend.schemas.registration import TeamRegistrationRequest, RegistrationResponse
from backend.services.validation_service import validate_registration, VALID_TRACKS

router = APIRouter(prefix="/api", tags=["Registration"])

def generate_team_id() -> str:
    digits = ''.join(random.choices(string.digits, k=6))
    return f"TEAM-{digits}"

@router.get("/tracks")
async def get_tracks():
    return {"tracks": VALID_TRACKS}

@router.post("/register", response_model=RegistrationResponse, status_code=status.HTTP_201_CREATED)
async def register_team(request: TeamRegistrationRequest, db: aiosqlite.Connection = Depends(get_db)):
    # 1. Run all backend validation checks
    await validate_registration(request, db)

    # 2. Generate unique Team ID
    team_id = generate_team_id()
    while True:
        async with db.execute("SELECT id FROM teams WHERE team_id = ?", (team_id,)) as cursor:
            if not await cursor.fetchone():
                break
        team_id = generate_team_id()

    try:
        # 3. Insert Team
        await db.execute(
            "INSERT INTO teams (team_id, team_name, track, idea_abstract) VALUES (?, ?, ?, ?)",
            (team_id, request.team_name.strip(), request.track, request.idea_abstract)
        )

        # 4. Insert Members
        for member in request.members:
            email_clean = member.email.strip().lower()
            phone_clean = ''.join(c for c in member.phone if c.isdigit())
            await db.execute(
                """INSERT INTO members 
                (team_id, full_name, email, phone, institution, year_of_study, dietary_preference, tshirt_size, age, is_leader)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    team_id,
                    member.full_name.strip(),
                    email_clean,
                    phone_clean,
                    member.institution.strip(),
                    member.year_of_study,
                    member.dietary_preference,
                    member.tshirt_size,
                    member.age,
                    1 if member.is_leader else 0
                )
            )

        await db.commit()

    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration database error: {str(e)}"
        )

    return RegistrationResponse(
        status="success",
        message="Registration successful! Please save your unique Team ID for check-in and support.",
        team_id=team_id,
        team_name=request.team_name,
        track=request.track,
        member_count=len(request.members)
    )
