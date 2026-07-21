import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient

logger = logging.getLogger("archscout_api.database")

# Database configurations
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = "cloud_scraper"
COLLECTION_NAME = "architectures"

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize motor async client
    logger.info("Connecting to MongoDB: %s", MONGO_URI)
    app.state.mongo_client = AsyncIOMotorClient(MONGO_URI)
    app.state.db = app.state.mongo_client[DB_NAME]
    app.state.collection = app.state.db[COLLECTION_NAME]
    yield
    # Shutdown: Close client
    logger.info("Closing MongoDB connection.")
    app.state.mongo_client.close()
