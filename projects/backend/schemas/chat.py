from pydantic import BaseModel, Field
from typing import List, Optional

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000, description="User question to AI chatbot")

class SourceCitation(BaseModel):
    section: str
    title: str

class ChatResponse(BaseModel):
    answer: str
    is_grounded: bool
    sources: List[SourceCitation]
    confidence_score: float
