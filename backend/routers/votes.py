from collections import Counter
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from database import get_database
from services.auth_service import get_current_user, parse_token, require_admin
from services.blockchain_service import blockchain_service
from services.encryption_service import encryption_service
from services.vote_service import vote_service

router = APIRouter(prefix="/votes", tags=["votes"])

_optional_bearer = HTTPBearer(auto_error=False)


class VoteBody(BaseModel):
    election_id: str
    candidate_id: str
    biometric_token: str


class RevealBody(BaseModel):
    private_key_pem: str


@router.post("/submit")
async def submit_vote(body: VoteBody, user: dict = Depends(get_current_user)):
    payload = user["token_payload"]
    if not payload.get("biometric_verified"):
        raise HTTPException(status_code=403, detail="Biometric verification required")

    token_payload = await parse_token(body.biometric_token)
    if token_payload.get("sub") != str(user["_id"]):
        raise HTTPException(status_code=401, detail="Invalid biometric token")

    return await vote_service.submit_vote(user, body.election_id, body.candidate_id, "votevault-anon-salt")


@router.get("/results/{election_id}")
async def get_results(
    election_id: str,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_optional_bearer)] = None,
):
    """Public endpoint — percentages only while active, full counts after results_published."""
    db = get_database()
    election = await db.elections.find_one({"_id": election_id})
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")

    candidates = await db.candidates.find({"election_id": election_id}).to_list(None)
    votes = await db.votes.find({"election_id": election_id}).to_list(None)
    total = len(votes)
    counts = Counter(v["candidate_id"] for v in votes)

    # Try to determine caller's role for admin full-count access
    is_admin = False
    if credentials:
        try:
            token_payload = await parse_token(credentials.credentials)
            db2 = get_database()
            caller = await db2.users.find_one({"_id": token_payload.get("sub")})
            if caller and caller.get("role") == "admin":
                is_admin = True
        except Exception:
            pass

    if election["status"] == "results_published" or is_admin:
        full = [{"id": c["_id"], "name": c["full_name"], "count": counts[c["_id"]]} for c in candidates]
        winner = max(full, key=lambda x: x["count"], default=None)
        return {"status": election["status"], "total": total, "results": full, "winner": winner}

    percentages = [
        {
            "id": c["_id"],
            "name": c["full_name"],
            "percentage": round((counts[c["_id"]] / total) * 100, 2) if total else 0.0,
        }
        for c in candidates
    ]
    return {"status": election["status"], "candidates": percentages}


@router.post("/reveal/{election_id}")
async def reveal_results(election_id: str, body: RevealBody, _: dict = Depends(require_admin)):
    db = get_database()
    election = await db.elections.find_one({"_id": election_id})
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    if election["status"] != "closed":
        raise HTTPException(status_code=409, detail="Election must be closed first")

    votes = await db.votes.find({"election_id": election_id}).to_list(None)
    tally: dict[str, int] = {}
    decrypt_errors = 0
    for vote in votes:
        try:
            decrypted = encryption_service.decrypt_vote_payload(body.private_key_pem, vote["encrypted_payload"])
            cid = decrypted["candidate_id"]
            tally[cid] = tally.get(cid, 0) + 1
        except Exception:
            decrypt_errors += 1

    if decrypt_errors:
        raise HTTPException(
            status_code=422,
            detail=f"Failed to decrypt {decrypt_errors} votes — wrong private key?",
        )

    chain_total = await blockchain_service.verify_vote_count(election_id)
    blockchain_verified = chain_total == len(votes)

    await db.elections.update_one(
        {"_id": election_id},
        {"$set": {"status": "results_published", "tally": tally, "revealed_at": datetime.now(timezone.utc)}},
    )

    winner_id = max(tally, key=lambda k: tally[k]) if tally else None
    winner = await db.candidates.find_one({"_id": winner_id}) if winner_id else None
    return {
        "winner": winner["full_name"] if winner else None,
        "results": [{"candidate_id": k, "count": v} for k, v in tally.items()],
        "blockchain_verified": blockchain_verified,
    }
