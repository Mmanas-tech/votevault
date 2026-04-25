from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from database import get_database
from services.auth_service import create_access_token, get_current_user
from services.biometric_service import biometric_service
from services.fraud_service import fraud_service

router = APIRouter(prefix="/biometric", tags=["biometric"])


class FaceBody(BaseModel):
    image_base64: str


@router.post("/register")
async def register_face(body: FaceBody, user: dict = Depends(get_current_user)):
    if user.get("role") not in {"admin", "voter", "candidate"}:
        raise HTTPException(status_code=403, detail="Forbidden")

    encrypted_embedding = biometric_service.register_embedding(body.image_base64)
    db = get_database()
    await db.users.update_one({"_id": user["_id"]}, {"$set": {"face_embedding": encrypted_embedding}})
    return {"status": "registered", "face_id": str(user["_id"])[:8]}


@router.post("/verify")
async def verify_face(body: FaceBody, user: dict = Depends(get_current_user)):
    payload = user["token_payload"]
    if payload.get("step") != "otp_done":
        raise HTTPException(status_code=403, detail="OTP step required")

    if not user.get("face_embedding"):
        raise HTTPException(status_code=404, detail="Face not registered")

    verified, confidence = biometric_service.verify_embedding(user["face_embedding"], body.image_base64)

    db = get_database()
    if not verified:
        fails = user.get("failed_attempts", 0) + 1
        blocked = fails >= 3
        await db.users.update_one(
            {"_id": user["_id"]},
            {
                "$set": {
                    "failed_attempts": fails,
                    "last_attempt_at": datetime.now(timezone.utc),
                    "is_blocked": blocked,
                }
            },
        )
        if blocked:
            await db.fraud_events.insert_one(
                {
                    "user_id": user["_id"],
                    "ip_hash": "unknown",
                    "event_type": "FACE_MISMATCH",
                    "severity": "high",
                    "action_taken": "blocked",
                    "details": {"confidence": confidence},
                    "created_at": datetime.now(timezone.utc),
                }
            )
        raise HTTPException(status_code=401, detail="Face verification failed")

    await db.users.update_one({"_id": user["_id"]}, {"$set": {"failed_attempts": 0}})
    token = create_access_token(str(user["_id"]), {"mfa_complete": True, "biometric_verified": True, "step": "biometric_done"})

    await db.audit_logs.insert_one(
        {
            "event_type": "FACE_VERIFIED",
            "user_id": user["_id"],
            "ip_address": "unknown",
            "user_agent": "api",
            "metadata": {"confidence": confidence},
            "timestamp": datetime.now(timezone.utc),
        }
    )

    await fraud_service.evaluate_attempt(str(user["_id"]), "127.0.0.1", {"face_confidence_score": confidence, "failed_attempts_count": 0})
    return {"verified": True, "confidence": confidence, "biometric_token": token}
