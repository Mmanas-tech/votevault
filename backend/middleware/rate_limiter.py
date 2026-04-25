from datetime import datetime

import structlog
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

logger = structlog.get_logger()


class RedisRateLimiterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, limit_per_second: int = 10):
        super().__init__(app)
        self.limit_per_second = limit_per_second

    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting if Redis is not yet initialised (startup phase)
        try:
            from redis_client import get_redis

            redis = get_redis()
        except RuntimeError:
            return await call_next(request)

        try:
            ip = request.client.host if request.client else "unknown"
            now = int(datetime.utcnow().timestamp())
            key = f"rl:{ip}:{now}"
            count = await redis.incr(key)
            if count == 1:
                await redis.expire(key, 2)
            if count > self.limit_per_second:
                return JSONResponse(status_code=429, content={"detail": "Too many requests"})
        except Exception as exc:
            logger.warning("rate_limiter_error", error=str(exc))

        return await call_next(request)
