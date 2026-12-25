import logging

from pymongo import AsyncMongoClient
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import PyMongoError

logger = logging.getLogger(__name__)


class Database:
    """Owns the MongoDB client. It connects on first use, so the API can start without it."""

    def __init__(self, uri: str, name: str) -> None:
        self._client: AsyncMongoClient = AsyncMongoClient(
            uri, serverSelectionTimeoutMS=5000, tz_aware=True
        )
        self.db: AsyncDatabase = self._client[name]

    async def is_healthy(self) -> bool:
        try:
            await self.db.command("ping")
        except PyMongoError as exc:
            logger.error("mongodb ping failed", extra={"error_type": type(exc).__name__})
            return False
        return True

    async def close(self) -> None:
        await self._client.close()
