import csv
import io
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel

from database import get_database
from services.auth_service import hash_password, require_admin

router = APIRouter(prefix="/admin", tags=["admin"])


class ElectionUpdateBody(BaseModel):
    title: str | None = None
    description: str | None = None


class EligibilityBody(BaseModel):
    is_eligible: bool


@router.post("/elections")
async def admin_create_election(payload: dict, admin: dict = Depends(require_admin)):
    db = get_database()
    payload["_id"] = str(uuid4())
    payload["status"] = "draft"
    payload["created_by"] = admin["_id"]
    payload["created_at"] = datetime.now(timezone.utc)
    await db.elections.insert_one(payload)
    return {"election_id": payload["_id"]}


@router.put("/elections/{election_id}")
async def admin_update_election(election_id: str, body: ElectionUpdateBody, _: dict = Depends(require_admin)):
    db = get_database()
    election = await db.elections.find_one({"_id": election_id})
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    if election["status"] != "draft":
        raise HTTPException(status_code=409, detail="Only draft elections can be updated")

    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    await db.elections.update_one({"_id": election_id}, {"$set": updates})
    return {"status": "updated"}


@router.post("/elections/{election_id}/start")
async def admin_start_election(election_id: str, _: dict = Depends(require_admin)):
    db = get_database()
    await db.elections.update_one({"_id": election_id}, {"$set": {"status": "active"}})
    return {"status": "active"}


@router.post("/elections/{election_id}/close")
async def admin_close_election(election_id: str, _: dict = Depends(require_admin)):
    db = get_database()
    await db.elections.update_one({"_id": election_id}, {"$set": {"status": "closed"}})
    return {"status": "closed"}


@router.get("/elections/{election_id}/audit")
async def election_audit(election_id: str, _: dict = Depends(require_admin)):
    db = get_database()
    return await db.audit_logs.find({"metadata.election_id": election_id}).sort("timestamp", -1).to_list(None)


@router.get("/fraud-events")
async def fraud_events(severity: str | None = None, _: dict = Depends(require_admin)):
    db = get_database()
    query = {"severity": severity} if severity else {}
    return await db.fraud_events.find(query).sort("created_at", -1).to_list(None)


@router.post("/voters/import")
async def import_voters(file: UploadFile = File(...), _: dict = Depends(require_admin)):
    db = get_database()
    content = (await file.read()).decode("utf-8")
    reader = csv.DictReader(io.StringIO(content))

    inserted = 0
    for row in reader:
        user = {
            "_id": str(uuid4()),
            "student_id": row["student_id"],
            "email": row["email"],
            "phone": row.get("phone", ""),
            "full_name": row["full_name"],
            "department": row.get("department", "General"),
            "year": int(row.get("year", 1)),
            "role": "voter",
            "password_hash": hash_password(row.get("password", "Password@123")),
            "otp_secret": None,
            "face_embedding": None,
            "has_voted": {},
            "is_eligible": True,
            "is_blocked": False,
            "failed_attempts": 0,
            "last_attempt_at": None,
            "created_at": datetime.now(timezone.utc),
        }
        await db.users.update_one({"student_id": user["student_id"]}, {"$setOnInsert": user}, upsert=True)
        inserted += 1

    return {"imported": inserted}


@router.put("/voters/{user_id}/eligibility")
async def voter_eligibility(user_id: str, body: EligibilityBody, _: dict = Depends(require_admin)):
    db = get_database()
    await db.users.update_one({"_id": user_id}, {"$set": {"is_eligible": body.is_eligible}})
    return {"status": "updated"}


@router.get("/stats")
async def admin_stats(_: dict = Depends(require_admin)):
    db = get_database()
    voters = await db.users.count_documents({"role": "voter"})
    votes = await db.votes.count_documents({})
    elections = await db.elections.count_documents({})
    return {"voters": voters, "votes": votes, "elections": elections}
