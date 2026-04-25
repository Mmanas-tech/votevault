from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


ElectionStatus = Literal["draft", "active", "closed", "results_published"]


class ElectionCreate(BaseModel):
    title: str
    description: str
    institution: str
    positions: list[str]
    start_time: datetime
    end_time: datetime
    eligible_departments: list[str] = Field(default_factory=list)


class ElectionInDB(ElectionCreate):
    id: str = Field(alias="_id")
    status: ElectionStatus = "draft"
    blockchain_contract_address: str
    election_public_key: str
    total_registered: int = 0
    created_by: str
    created_at: datetime
    tally: dict[str, int] = Field(default_factory=dict)
