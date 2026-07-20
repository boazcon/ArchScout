import logging
from motor.motor_asyncio import AsyncIOMotorClient

from .models import MongoConfig, ArchitecturalStructure
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

class MongoStorage:
    """Handles asynchronous interaction and inserts into MongoDB."""

    def __init__(self, config: MongoConfig):
        self.config = config
        self._client = AsyncIOMotorClient(self.config.uri)
        self._db = self._client[self.config.database]
        self._collection = self._db[self.config.collection]

    async def save_if_unique(self, structure: ArchitecturalStructure, source_url: str) -> bool:
        """
        Saves the architectural structure to MongoDB only if a document 
        with the same title does not already exist.
        
        Args:
            structure: The ArchitecturalStructure model to save.
            source_url: The URL of the website where the architecture was scraped.
            
        Returns:
            True if the document was successfully saved, False if it already exists (skipped).
        """
        # Formulate a case-insensitive regex query to find matching titles
        query = {
            "title": {
                "$regex": f"^{structure.title}$",
                "$options": "i"
            }
        }
        
        logger.info("Checking MongoDB for existing architecture with title: %s", structure.title)
        
        try:
            existing = await self._collection.find_one(query)
            if existing:
                logger.warning(
                    "Architecture document with title '%s' already exists. Skipping database insert to prevent duplicates.", 
                    structure.title
                )
                return False

            # Convert Pydantic v2 model to a standard dictionary
            doc = structure.model_dump()
            
            # Enrich document with metadata
            doc["source_url"] = source_url
            doc["scraped_at"] = datetime.now(timezone.utc)
            
            logger.info("Inserting unique architecture document '%s' into MongoDB...", structure.title)
            await self._collection.insert_one(doc)
            logger.info("Successfully saved document to collection '%s'", self.config.collection)
            return True
            
        except Exception as e:
            logger.exception("Failed to write to MongoDB: %s", e)
            raise e
