from fastapi import APIRouter, Depends
from pydantic import BaseModel

from services.auth_service import require_admin
from services.fraud_service import fraud_service

router = APIRouter(prefix="/fraud", tags=["fraud"])


class FraudCheckBody(BaseModel):
    user_id: str
    ip: str
    feature_payload: dict


@router.post("/check")
async def check_fraud(body: FraudCheckBody, _: dict = Depends(require_admin)):
    return await fraud_service.evaluate_attempt(body.user_id, body.ip, body.feature_payload)


@router.get("/report")
async def fraud_report(_: dict = Depends(require_admin)):
    return {"status": "ok", "message": "Use /admin/fraud-events for full fraud logs"}
