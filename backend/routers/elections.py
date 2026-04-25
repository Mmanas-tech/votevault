from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from database import get_database
from services.auth_service import require_admin
from services.encryption_service import encryption_service
from socket_manager import emit_election_closed, emit_election_started

router = APIRouter(prefix="/elections", tags=["elections"])


class ElectionBody(BaseModel):
    title: str
    description: str
    institution: str
    positions: list[str]
    start_time: datetime
    end_time: datetime
    eligible_departments: list[str] = []


@router.get("")
async def list_elections():
    db = get_database()
    return await db.elections.find().sort("created_at", -1).to_list(None)


@router.post("")
async def create_election(body: ElectionBody, admin: dict = Depends(require_admin)):
    if body.start_time >= body.end_time:
        raise HTTPException(status_code=400, detail="Invalid date range")

    election_id = str(uuid4())
    public_key, private_key = encryption_service.generate_election_keys()
    db = get_database()
    await db.elections.insert_one(
        {
            "_id": election_id,
            "title": body.title,
            "description": body.description,
            "institution": body.institution,
            "positions": body.positions,
            "start_time": body.start_time,
            "end_time": body.end_time,
            "status": "draft",
            "blockchain_contract_address": "",
            "eligible_departments": body.eligible_departments,
            "total_registered": 0,
            "created_by": admin["_id"],
            "created_at": datetime.now(timezone.utc),
            "election_public_key": public_key,
        }
    )
    return {"election_id": election_id, "private_key_pem": private_key}


@router.post("/{election_id}/start")
async def start_election(election_id: str, _: dict = Depends(require_admin)):
    db = get_database()
    election = await db.elections.find_one({"_id": election_id})
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    await db.elections.update_one({"_id": election_id}, {"$set": {"status": "active"}})
    await emit_election_started(election_id, election["title"], election["end_time"].isoformat())
    return {"status": "active"}


@router.post("/{election_id}/close")
async def close_election(election_id: str, _: dict = Depends(require_admin)):
    db = get_database()
    election = await db.elections.find_one({"_id": election_id})
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    await db.elections.update_one({"_id": election_id}, {"$set": {"status": "closed"}})
    await emit_election_closed(election_id, election["title"])
    return {"status": "closed"}
