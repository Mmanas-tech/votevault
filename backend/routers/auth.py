from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr

from database import get_database
from services.auth_service import (
    blacklist_token,
    create_access_token,
    create_refresh_token,
    get_current_user,
    hash_password,
    parse_token,
    require_mfa_complete,
    verify_password,
)
from services.encryption_service import encryption_service
from services.otp_service import otp_service
from utils.validators import validate_student_id

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterBody(BaseModel):
    student_id: str
    email: EmailStr
    phone: str
    full_name: str
    department: str
    year: int
    password: str


class LoginBody(BaseModel):
    student_id: str
    password: str


class OTPVerifyBody(BaseModel):
    otp_code: str


class RefreshBody(BaseModel):
    refresh_token: str


@router.post("/register")
async def register(body: RegisterBody):
    if not validate_student_id(body.student_id):
        raise HTTPException(status_code=400, detail="Invalid student id format")

    db = get_database()
    if await db.users.find_one({"student_id": body.student_id}):
        raise HTTPException(status_code=409, detail="Student already exists")

    user_id = str(uuid4())
    await db.users.insert_one(
        {
            "_id": user_id,
            "student_id": body.student_id,
            "email": body.email,
            "phone": body.phone,
            "full_name": body.full_name,
            "department": body.department,
            "year": body.year,
            "role": "voter",
            "password_hash": hash_password(body.password),
            "otp_secret": None,
            "face_embedding": None,
            "has_voted": {},
            "is_eligible": True,
            "is_blocked": False,
            "failed_attempts": 0,
            "last_attempt_at": None,
            "created_at": datetime.now(timezone.utc),
        }
    )
    return {"status": "registered", "user_id": user_id}


@router.post("/login")
async def login(body: LoginBody):
    db = get_database()
    user = await db.users.find_one({"student_id": body.student_id})
    if not user or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if user.get("is_blocked"):
        raise HTTPException(status_code=403, detail="Account blocked")

    access = create_access_token(str(user["_id"]), {"mfa_complete": False, "step": "login"})
    refresh = create_refresh_token(str(user["_id"]))
    return {
        "access_token": access,
        "refresh_token": refresh,
        "user_partial": {
            "id": user["_id"],
            "student_id": user["student_id"],
            "full_name": user["full_name"],
            "role": user["role"],
        },
    }


@router.post("/otp/send")
async def send_otp(user: dict = Depends(get_current_user)):
    payload = user["token_payload"]
    if payload.get("mfa_complete"):
        raise HTTPException(status_code=400, detail="MFA already complete")

    generated_secret = await otp_service.generate_and_send(user["student_id"], user["email"], user.get("otp_secret"))

    if generated_secret:
        db = get_database()
        await db.users.update_one({"_id": user["_id"]}, {"$set": {"otp_secret": generated_secret}})

    return {"status": "sent"}


@router.post("/otp/verify")
async def verify_otp(body: OTPVerifyBody, user: dict = Depends(get_current_user)):
    payload = user["token_payload"]
    if payload.get("mfa_complete"):
        raise HTTPException(status_code=400, detail="MFA already complete")

    ok = await otp_service.verify(user["student_id"], body.otp_code)
    if not ok:
        raise HTTPException(status_code=401, detail="Invalid OTP")

    token = create_access_token(str(user["_id"]), {"mfa_complete": True, "step": "otp_done"})
    return {"access_token": token, "step": "otp_done"}


@router.post("/refresh")
async def refresh(body: RefreshBody):
    payload = await parse_token(body.refresh_token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=400, detail="Invalid refresh token")
    return {"access_token": create_access_token(payload["sub"], {"mfa_complete": True})}


@router.post("/logout")
async def logout(user: dict = Depends(get_current_user)):
    await blacklist_token(user["token_payload"])
    return {"status": "logged_out"}


@router.get("/me")
async def me(user: dict = Depends(require_mfa_complete)):
    return {
        "id": user["_id"],
        "student_id": user["student_id"],
        "email": user["email"],
        "full_name": user["full_name"],
        "department": user["department"],
        "year": user["year"],
        "role": user["role"],
        "is_eligible": user["is_eligible"],
        "is_blocked": user["is_blocked"],
    }
