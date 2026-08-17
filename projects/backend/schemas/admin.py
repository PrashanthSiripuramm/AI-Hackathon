from pydantic import BaseModel
from typing import List, Optional

class AdminLoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class AdminMemberDetail(BaseModel):
    full_name: str
    email: str
    phone: str
    institution: str
    year_of_study: str
    dietary_preference: str
    tshirt_size: str
    age: int
    is_leader: bool

class AdminTeamDetail(BaseModel):
    id: int
    team_id: str
    team_name: str
    track: str
    idea_abstract: Optional[str]
    created_at: str
    members: List[AdminMemberDetail]

class RegistrationStatsResponse(BaseModel):
    total_teams: int
    total_participants: int
    track_distribution: dict
    dietary_breakdown: dict
