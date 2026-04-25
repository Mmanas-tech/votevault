from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware import Middleware

from config import settings
from database import close_mongo_connection, connect_to_mongo, get_database
from middleware.auth_middleware import SecurityHeadersMiddleware
from middleware.ip_filter import SuspiciousIPFilterMiddleware
from middleware.rate_limiter import RedisRateLimiterMiddleware
from ml.face_model import face_verification_service
from redis_client import close_redis, get_redis, init_redis
from routers import admin, auth, biometric, candidates, elections, fraud, votes
from socket_manager import socket_app

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(_: FastAPI):
    # ── MongoDB ──────────────────────────────────────────────────────────
    try:
        await connect_to_mongo()
        logger.info("mongodb_connected")
    except Exception as exc:
        logger.error("mongodb_connection_failed", error=str(exc))

    # ── Redis ─────────────────────────────────────────────────────────────
    try:
        await init_redis()
        logger.info("redis_connected")
    except Exception as exc:
        logger.error("redis_connection_failed", error=str(exc))

    # ── ML warm-up (non-blocking) ─────────────────────────────────────────
    try:
        face_verification_service.warmup()
    except Exception as exc:
        logger.warning("face_model_warmup_failed", error=str(exc))

    logger.info("startup_complete")
    yield

    # ── Shutdown ──────────────────────────────────────────────────────────
    try:
        await close_redis()
    except Exception:
        pass
    try:
        await close_mongo_connection()
    except Exception:
        pass
    logger.info("shutdown_complete")


middleware = [
    Middleware(SecurityHeadersMiddleware),
    Middleware(SuspiciousIPFilterMiddleware),
    Middleware(RedisRateLimiterMiddleware, limit_per_second=10),
]

app = FastAPI(
    title="VoteVault API",
    version="1.0.0",
    description="Secure Campus Elections Platform",
    lifespan=lifespan,
    middleware=middleware,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/socket.io", socket_app)

app.include_router(auth.router, prefix=settings.api_prefix)
app.include_router(elections.router, prefix=settings.api_prefix)
app.include_router(candidates.router, prefix=settings.api_prefix)
app.include_router(votes.router, prefix=settings.api_prefix)
app.include_router(admin.router, prefix=settings.api_prefix)
app.include_router(biometric.router, prefix=settings.api_prefix)
app.include_router(fraud.router, prefix=settings.api_prefix)


@app.exception_handler(HTTPException)
async def http_exception_handler(_: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"detail": exc.errors()})


@app.exception_handler(Exception)
async def generic_exception_handler(_: Request, exc: Exception):
    logger.exception("unhandled_error", error=str(exc))
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/health")
async def health():
    db_ok = "ok"
    redis_ok = "ok"
    chain_ok = "ok"

    try:
        db = get_database()
        await db.command("ping")
    except Exception:
        db_ok = "error"

    try:
        redis = get_redis()
        await redis.ping()
    except Exception:
        redis_ok = "error"

    return {"status": "ok", "db": db_ok, "redis": redis_ok, "blockchain": chain_ok}
