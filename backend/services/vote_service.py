from datetime import datetime, timezone

from fastapi import HTTPException

from database import get_database
from redis_client import get_redis
from services.blockchain_service import blockchain_service
from services.encryption_service import encryption_service
from services.result_service import result_service
from socket_manager import emit_vote_update
from utils.anonymizer import anonymous_vote_id
from utils.crypto import sha256_hex


class VoteService:
    async def submit_vote(self, user: dict, election_id: str, candidate_id: str, anon_salt: str) -> dict:
        db = get_database()
        redis = get_redis()

        election = await db.elections.find_one({"_id": election_id})
        if not election:
            raise HTTPException(status_code=404, detail="Election not found")

        now = datetime.now(timezone.utc)

        # Make datetimes timezone-aware for comparison
        start = election["start_time"]
        end = election["end_time"]
        if start.tzinfo is None:
            import pytz
            start = pytz.utc.localize(start)
            end = pytz.utc.localize(end)

        if election["status"] != "active" or not (start <= now <= end):
            raise HTTPException(status_code=409, detail="Election is not active")

        if user.get("has_voted", {}).get(election_id):
            raise HTTPException(status_code=409, detail="Vote already submitted")

        candidate = await db.candidates.find_one({"_id": candidate_id, "election_id": election_id})
        if not candidate:
            raise HTTPException(status_code=400, detail="Invalid candidate for election")

        anon_id = anonymous_vote_id(str(user["_id"]), election_id, anon_salt)
        if await redis.exists(f"vote_guard:{anon_id}"):
            raise HTTPException(status_code=409, detail="Duplicate vote detected")

        payload = {
            "candidate_id": candidate_id,
            "timestamp": now.isoformat(),
            "anonymous_vote_id": anon_id,
        }
        encrypted_payload = encryption_service.encrypt_vote_payload(election["election_public_key"], payload)

        # Compute keccak256 without requiring web3 at module level
        try:
            from web3 import Web3
            vote_hash = Web3.keccak(text=encrypted_payload).hex()
        except ImportError:
            import hashlib
            vote_hash = "0x" + hashlib.sha3_256(encrypted_payload.encode()).hexdigest()

        tx_hash = await blockchain_service.cast_vote(election_id, vote_hash)

        vote_doc = {
            "election_id": election_id,
            "candidate_id": candidate_id,
            "encrypted_payload": encrypted_payload,
            "blockchain_tx_hash": tx_hash,
            "timestamp": now,
        }
        insert = await db.votes.insert_one(vote_doc)

        await db.users.update_one(
            {"_id": user["_id"]},
            {"$set": {f"has_voted.{election_id}": True}},
        )

        ttl = int((end - now).total_seconds())
        if ttl > 0:
            await redis.setex(f"vote_guard:{anon_id}", ttl, "1")

        percentages = await result_service.live_percentages(election_id)
        total_votes = await db.votes.count_documents({"election_id": election_id})
        registered = max(election.get("total_registered", 1), 1)
        turnout = round((total_votes / registered) * 100, 2)
        await emit_vote_update(election_id, total_votes, turnout, percentages)

        await db.audit_logs.insert_one(
            {
                "event_type": "VOTE_SUBMITTED",
                "user_id": None,
                "ip_address": sha256_hex("0.0.0.0"),
                "user_agent": "api",
                "metadata": {"anon_vote": anon_id[:16], "election_id": election_id},
                "timestamp": now,
            }
        )

        return {
            "tx_hash": tx_hash,
            "timestamp": now.isoformat(),
            "receipt_id": f"rcpt_{insert.inserted_id}",
        }


vote_service = VoteService()
