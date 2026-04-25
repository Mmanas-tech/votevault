import structlog
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

logger = structlog.get_logger()


class SuspiciousIPFilterMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip if Redis is not yet initialised
        try:
            from redis_client import get_redis

            redis = get_redis()
        except RuntimeError:
            return await call_next(request)

        try:
            from utils.crypto import sha256_hex

            ip = request.client.host if request.client else "unknown"
            ip_hash = sha256_hex(ip)
            if await redis.exists(f"blocked_ip:{ip_hash}"):
                return JSONResponse(status_code=403, content={"detail": "IP blocked"})
        except Exception as exc:
            logger.warning("ip_filter_error", error=str(exc))

        return await call_next(request)
