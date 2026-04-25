from datetime import datetime

from pydantic import BaseModel, Field


class Achievement(BaseModel):
    year: int
    title: str
    institution: str
    icon: str


class CandidateCreate(BaseModel):
    election_id: str
    user_id: str
    position: str
    full_name: str
    photo_url: str
    manifesto: str
    achievements: list[Achievement] = Field(default_factory=list)
    frame_start: int
    frame_end: int
    accent_color: str


class CandidateInDB(CandidateCreate):
    id: str = Field(alias="_id")
    manifesto_score: float = 0.0
    vote_count: int = 0
    created_at: datetime
