import logging
from typing import Optional
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient

from models.pydantic_models import MongoConfig, ArchitecturalStructure

logger = logging.getLogger(__name__)

class MongoStorage:
    """Handles asynchronous interaction and inserts into MongoDB."""

    def __init__(self, config: MongoConfig):
        self.config = config
        self._client = AsyncIOMotorClient(self.config.uri)
        self._db = self._client[self.config.database]
        self._collection = self._db[self.config.collection]

    async def save_if_unique(self, structure: ArchitecturalStructure, source_url: Optional[str] = None) -> bool:
        """
        Saves the architectural structure to MongoDB only if a document 
        with the same structural data signature does not already exist.
        
        Args:
            structure: The ArchitecturalStructure model to save.
            source_url: Optional URL of the website where the architecture was scraped.
            
        Returns:
            True if the document was successfully saved, False if it already exists (skipped).
        """
        signature = structure.compute_data_signature()
        effective_url = source_url or structure.source_url
        
        # Deduplicate strictly based on unique data signature hash
        query = {"data_signature": signature}
        
        logger.info("Checking MongoDB for existing architecture (signature: %s, title: '%s')", signature, structure.title)
        
        try:
            existing = await self._collection.find_one(query)
            if existing:
                logger.warning(
                    "Architecture document with identical signature '%s' or source_url '%s' (title: '%s') already exists. Skipping database insert.", 
                    signature,
                    effective_url,
                    structure.title
                )
                return False

            # Convert Pydantic v2 model to a standard dictionary
            doc = structure.model_dump()
            
            # Enrich document with metadata and data signature
            doc["data_signature"] = signature
            doc["source_url"] = source_url or doc.get("source_url") or "google_search_grounding"
            doc["created_at"] = datetime.now(timezone.utc)
            
            logger.info("Inserting unique architecture document '%s' (signature: %s) into MongoDB...", structure.title, signature)
            await self._collection.insert_one(doc)
            logger.info("Successfully saved document to collection '%s'", self.config.collection)
            return True
            
        except Exception as e:
            logger.exception("Failed to write to MongoDB: %s", e)
            raise e
