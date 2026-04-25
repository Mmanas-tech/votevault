from datetime import datetime

from pydantic import BaseModel, Field


class VoteSubmit(BaseModel):
    election_id: str
    candidate_id: str
    biometric_token: str


class VoteInDB(BaseModel):
    id: str = Field(alias="_id")
    election_id: str
    candidate_id: str
    encrypted_payload: str
    blockchain_tx_hash: str
    timestamp: datetime
