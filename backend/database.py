from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo.errors import ConnectionFailure

from config import settings


_client: Optional[AsyncIOMotorClient] = None
_db: Optional[AsyncIOMotorDatabase] = None


async def connect_to_mongo() -> None:
    global _client, _db
    if _client is not None:
        return

    _client = AsyncIOMotorClient(settings.mongo_uri)
    # Guard against URI with no default DB.
    db = _client.get_default_database(default=settings.mongo_db_name)
    await db.command("ping")
    _db = db


async def close_mongo_connection() -> None:
    global _client, _db
    if _client:
        _client.close()
    _client = None
    _db = None


def get_database() -> AsyncIOMotorDatabase:
    if _db is None:
        raise ConnectionFailure("MongoDB is not connected")
    return _db
