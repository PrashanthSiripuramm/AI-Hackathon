import io
import csv
import aiosqlite
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import StreamingResponse
from backend.database.db import get_db
from backend.auth.jwt_auth import verify_password, create_access_token, get_current_admin
from backend.schemas.admin import AdminLoginRequest, TokenResponse, RegistrationStatsResponse

router = APIRouter(prefix="/api/admin", tags=["Admin Dashboard"])

@router.post("/login", response_model=TokenResponse)
async def admin_login(credentials: AdminLoginRequest, db: aiosqlite.Connection = Depends(get_db)):
    async with db.execute("SELECT * FROM admin_users WHERE username = ?", (credentials.username,)) as cursor:
        admin = await cursor.fetchone()

    if not admin or not verify_password(credentials.password, admin["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(data={"sub": admin["username"]})
    return TokenResponse(access_token=token)

@router.get("/registrations")
async def get_registrations(
    search: str = Query(None, description="Search team name, team ID, or member name"),
    track: str = Query(None, description="Filter by track name"),
    db: aiosqlite.Connection = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    query = "SELECT * FROM teams WHERE 1=1"
    params = []

    if track:
        query += " AND track = ?"
        params.append(track)

    if search:
        query += " AND (LOWER(team_name) LIKE ? OR LOWER(team_id) LIKE ?)"
        term = f"%{search.lower()}%"
        params.extend([term, term])

    query += " ORDER BY created_at DESC"

    async with db.execute(query, params) as cursor:
        teams = await cursor.fetchall()

    result = []
    for team in teams:
        async with db.execute("SELECT * FROM members WHERE team_id = ?", (team["team_id"],)) as m_cursor:
            members = await m_cursor.fetchall()
            
        result.append({
            "id": team["id"],
            "team_id": team["team_id"],
            "team_name": team["team_name"],
            "track": team["track"],
            "idea_abstract": team["idea_abstract"],
            "created_at": team["created_at"],
            "member_count": len(members),
            "members": [dict(m) for m in members]
        })

    return {"teams": result}

@router.get("/stats", response_model=RegistrationStatsResponse)
async def get_registration_stats(
    db: aiosqlite.Connection = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    async with db.execute("SELECT COUNT(*) as count FROM teams") as cursor:
        total_teams = (await cursor.fetchone())["count"]

    async with db.execute("SELECT COUNT(*) as count FROM members") as cursor:
        total_participants = (await cursor.fetchone())["count"]

    async with db.execute("SELECT track, COUNT(*) as count FROM teams GROUP BY track") as cursor:
        tracks = await cursor.fetchall()
        track_distribution = {row["track"]: row["count"] for row in tracks}

    async with db.execute("SELECT dietary_preference, COUNT(*) as count FROM members GROUP BY dietary_preference") as cursor:
        diets = await cursor.fetchall()
        dietary_breakdown = {row["dietary_preference"]: row["count"] for row in diets}

    return RegistrationStatsResponse(
        total_teams=total_teams,
        total_participants=total_participants,
        track_distribution=track_distribution,
        dietary_breakdown=dietary_breakdown
    )

@router.get("/export")
async def export_registrations_csv(
    db: aiosqlite.Connection = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Team ID", "Team Name", "Track", "Idea Abstract", "Created At",
        "Member Name", "Email", "Phone", "Institution", "Year of Study",
        "Dietary Preference", "T-Shirt Size", "Age", "Is Leader"
    ])

    async with db.execute("SELECT * FROM teams ORDER BY created_at DESC") as cursor:
        teams = await cursor.fetchall()

    for team in teams:
        async with db.execute("SELECT * FROM members WHERE team_id = ?", (team["team_id"],)) as m_cursor:
            members = await m_cursor.fetchall()
            for m in members:
                writer.writerow([
                    team["team_id"], team["team_name"], team["track"], team["idea_abstract"], team["created_at"],
                    m["full_name"], m["email"], m["phone"], m["institution"], m["year_of_study"],
                    m["dietary_preference"], m["tshirt_size"], m["age"], "Yes" if m["is_leader"] else "No"
                ])

    output.seek(0)
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode("utf-8")),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=innovate_ai_registrations.csv"}
    )
