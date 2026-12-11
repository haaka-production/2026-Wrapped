"""MongoDB async client management using PyMongo Async."""

from pymongo import AsyncMongoClient
from pymongo.asynchronous.database import AsyncDatabase

from techrap.core.config import get_settings


class MongoManager:
    """Manages the PyMongo AsyncMongoClient lifecycle."""

    client: AsyncMongoClient | None = None

    def connect(self) -> AsyncMongoClient:
        """Initialize the AsyncMongoClient if not already connected."""
        if self.client is None:
            settings = get_settings()
            self.client = AsyncMongoClient(
                settings.mongodb_uri,
                serverSelectionTimeoutMS=3000,
            )
        return self.client

    async def close(self) -> None:
        """Close the MongoDB client connection."""
        if self.client is not None:
            await self.client.close()
            self.client = None

    def get_database(self) -> AsyncDatabase:
        """Return the configured TechRap MongoDB database."""
        client = self.connect()
        settings = get_settings()
        return client[settings.mongodb_db]

    async def ping(self) -> bool:
        """Return True if MongoDB responds to ping, False otherwise."""
        try:
            client = self.connect()
            await client.admin.command("ping")
            return True
        except Exception:
            return False


mongo_manager = MongoManager()
