import aiosqlite
from fastapi import HTTPException, status
from backend.schemas.registration import TeamRegistrationRequest

VALID_TRACKS = [
    "Healthcare AI",
    "FinTech AI",
    "Climate & Sustainability",
    "Agentic Tools",
    "Accessibility",
    "Open Innovation"
]

async def validate_registration(request: TeamRegistrationRequest, db: aiosqlite.Connection):
    # 1. Track validation
    if request.track not in VALID_TRACKS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid track '{request.track}'. Must be one of: {', '.join(VALID_TRACKS)}"
        )

    # 2. Team size validation (2 to 4 members)
    if len(request.members) < 2 or len(request.members) > 4:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Per Section 2.2 of the Rulebook, teams must have between 2 and 4 members. Solo participation is not permitted."
        )

    # 3. Duplicate Team Name Check
    async with db.execute("SELECT id FROM teams WHERE LOWER(team_name) = LOWER(?)", (request.team_name.strip(),)) as cursor:
        if await cursor.fetchone():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Team name '{request.team_name}' is already registered. Please choose a unique team name."
            )

    # 4. Check Member Age & Emails/Phones
    emails_in_req = set()
    phones_in_req = set()

    for member in request.members:
        if member.age < 17:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Member '{member.full_name}' is under 17 years old. Per Section 2.1 of the Rulebook, minimum age for participation is 17."
            )

        email_clean = member.email.strip().lower()
        phone_clean = ''.join(c for c in member.phone if c.isdigit())

        if email_clean in emails_in_req:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Duplicate email '{member.email}' found within your registration submission."
            )
        emails_in_req.add(email_clean)

        if phone_clean in phones_in_req:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Duplicate phone number '{member.phone}' found within your registration submission."
            )
        phones_in_req.add(phone_clean)

        # Check DB for duplicate email or phone in existing teams
        async with db.execute("SELECT team_id FROM members WHERE LOWER(email) = ?", (email_clean,)) as cursor:
            existing = await cursor.fetchone()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Participant with email '{member.email}' is already registered with team '{existing['team_id']}'. Per Section 2.2, each participant may register with only one team."
                )

        async with db.execute("SELECT team_id FROM members WHERE phone = ?", (phone_clean,)) as cursor:
            existing = await cursor.fetchone()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Participant with phone '{member.phone}' is already registered with team '{existing['team_id']}'."
                )
