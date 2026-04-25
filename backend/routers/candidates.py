from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from database import get_database
from services.auth_service import get_current_user, require_admin
from utils.validators import sanitize_text

router = APIRouter(prefix="/candidates", tags=["candidates"])


class CandidateBody(BaseModel):
    election_id: str
    user_id: str
    position: str
    full_name: str
    photo_url: str
    manifesto: str
    achievements: list[dict]
    frame_start: int
    frame_end: int
    accent_color: str


@router.get("")
async def list_candidates(election_id: str | None = None):
    db = get_database()
    query = {"election_id": election_id} if election_id else {}
    return await db.candidates.find(query).to_list(None)


@router.get("/{candidate_id}/achievements")
async def candidate_achievements(candidate_id: str):
    db = get_database()
    candidate = await db.candidates.find_one({"_id": candidate_id})
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return candidate.get("achievements", [])


@router.post("")
async def create_candidate(body: CandidateBody, _: dict = Depends(require_admin)):
    db = get_database()
    election = await db.elections.find_one({"_id": body.election_id})
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    if election["status"] != "draft":
        raise HTTPException(status_code=409, detail="Can only modify candidates in draft election")

    candidate_id = str(uuid4())
    await db.candidates.insert_one(
        {
            "_id": candidate_id,
            "election_id": body.election_id,
            "user_id": body.user_id,
            "position": sanitize_text(body.position),
            "full_name": sanitize_text(body.full_name),
            "photo_url": body.photo_url,
            "manifesto": sanitize_text(body.manifesto),
            "manifesto_score": 4.2,
            "achievements": body.achievements,
            "frame_start": body.frame_start,
            "frame_end": body.frame_end,
            "accent_color": body.accent_color,
            "vote_count": 0,
            "created_at": datetime.now(timezone.utc),
        }
    )
    return {"candidate_id": candidate_id}


@router.delete("/{candidate_id}")
async def delete_candidate(candidate_id: str, _: dict = Depends(require_admin)):
    db = get_database()
    candidate = await db.candidates.find_one({"_id": candidate_id})
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    election = await db.elections.find_one({"_id": candidate["election_id"]})
    if election["status"] != "draft":
        raise HTTPException(status_code=409, detail="Cannot remove candidate after election starts")

    await db.candidates.delete_one({"_id": candidate_id})
    return {"status": "deleted"}
