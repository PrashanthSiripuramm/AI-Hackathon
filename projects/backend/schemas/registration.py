from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import List, Optional

class MemberSchema(BaseModel):
    full_name: str = Field(..., min_length=2, description="Full name of member")
    email: EmailStr = Field(..., description="Email address")
    phone: str = Field(..., min_length=10, max_length=15, description="Contact phone number")
    institution: str = Field(..., min_length=2, description="College / University / School")
    year_of_study: str = Field(..., description="Year of study (e.g. 1st Year, 2nd Year, Postgraduate)")
    dietary_preference: str = Field(..., description="Dietary preference (Vegetarian, Vegan, Jain, Gluten-free, None)")
    tshirt_size: str = Field(..., description="T-shirt size (S, M, L, XL, XXL)")
    age: int = Field(..., ge=17, description="Age in years (Must be at least 17)")
    is_leader: bool = False

    @field_validator('phone')

    def validate_phone(cls, v):
        clean = ''.join(c for c in v if c.isdigit() or c == '+')
        if len(clean) < 10:
            raise ValueError('Phone number must contain at least 10 digits')
        return v

class TeamRegistrationRequest(BaseModel):
    team_name: str = Field(..., min_length=3, max_length=50, description="Team name")
    track: str = Field(..., description="Chosen track")
    idea_abstract: Optional[str] = Field(None, max_length=500, description="One-line idea abstract")
    members: List[MemberSchema] = Field(..., description="Team members (2 to 4 members)")

    @field_validator('members')

    def validate_team_size(cls, members):
        if len(members) < 2 or len(members) > 4:
            raise ValueError("Team must have between 2 and 4 members (solo participation is not permitted).")
        leaders = [m for m in members if m.is_leader]
        if len(leaders) == 0:
            # Set first member as leader by default
            members[0].is_leader = True
        return members

class RegistrationResponse(BaseModel):
    status: str
    message: str
    team_id: str
    team_name: str
    track: str
    member_count: int
