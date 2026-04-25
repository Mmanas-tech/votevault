from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    student_id: str
    email: EmailStr
    phone: str
    full_name: str
    department: str
    year: int = Field(ge=1, le=5)
    password: str = Field(min_length=8)
    role: Literal["voter", "candidate", "admin"] = "voter"


class UserInDB(BaseModel):
    id: str = Field(alias="_id")
    student_id: str
    email: EmailStr
    phone: str
    full_name: str
    department: str
    year: int
    role: Literal["voter", "candidate", "admin"]
    password_hash: str
    otp_secret: str | None = None
    face_embedding: str | None = None
    has_voted: dict[str, bool] = Field(default_factory=dict)
    is_eligible: bool = True
    is_blocked: bool = False
    failed_attempts: int = 0
    last_attempt_at: datetime | None = None
    created_at: datetime


class UserPublic(BaseModel):
    id: str
    student_id: str
    email: EmailStr
    full_name: str
    department: str
    year: int
    role: Literal["voter", "candidate", "admin"]
    is_eligible: bool
    is_blocked: bool
