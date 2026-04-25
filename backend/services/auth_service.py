from datetime import timedelta
from typing import Annotated, Any

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from passlib.context import CryptContext

from config import settings
from database import get_database
from redis_client import get_redis
from utils.crypto import create_jwt_token, decode_jwt_token

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)
security = HTTPBearer(auto_error=True)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return pwd_context.verify(password, password_hash)


def create_access_token(user_id: str, extra_claims: dict[str, Any]) -> str:
    return create_jwt_token(
        user_id,
        extra_claims,
        timedelta(minutes=settings.access_token_expire_minutes),
    )


def create_refresh_token(user_id: str) -> str:
    return create_jwt_token(
        user_id,
        {"type": "refresh"},
        timedelta(days=settings.refresh_token_expire_days),
    )


async def blacklist_token(payload: dict[str, Any]) -> None:
    redis = get_redis()
    ttl = max(int(payload["exp"] - payload["iat"]), 1)
    await redis.setex(f"blacklist:{payload['jti']}", ttl, "1")


async def parse_token(token: str) -> dict[str, Any]:
    try:
        payload = decode_jwt_token(token)
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc

    redis = get_redis()
    if await redis.exists(f"blacklist:{payload['jti']}"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token blacklisted")
    return payload


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Security(security)],
) -> dict[str, Any]:
    payload = await parse_token(credentials.credentials)
    db = get_database()
    user = await db.users.find_one({"_id": payload["sub"]})
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return {**user, "token_payload": payload}


async def require_mfa_complete(user: Annotated[dict, Depends(get_current_user)]) -> dict:
    if not user["token_payload"].get("mfa_complete"):
        raise HTTPException(status_code=403, detail="MFA incomplete")
    return user


async def require_admin(user: Annotated[dict, Depends(require_mfa_complete)]) -> dict:
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    return user
