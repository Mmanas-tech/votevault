from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class AuditLogCreate(BaseModel):
    event_type: str
    user_id: str | None = None
    ip_address: str
    user_agent: str
    metadata: dict = Field(default_factory=dict)


class AuditLogInDB(AuditLogCreate):
    id: str = Field(alias="_id")
    timestamp: datetime


class FraudEvent(BaseModel):
    id: str = Field(alias="_id")
    user_id: str
    ip_hash: str
    event_type: str
    severity: Literal["low", "medium", "high", "critical"]
    action_taken: str
    details: dict
    created_at: datetime
