import logging
from bson import ObjectId
from bson.errors import InvalidId
from dotenv import load_dotenv
from typing import Optional
from fastapi import FastAPI, APIRouter, BackgroundTasks, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from models.pydantic_models import ArchitectureRequirements
from api.function_helper import run_background_crawl, adapt_architecture_with_llm
from db.database import lifespan
from db.queries import build_recommendation_pipeline

# Load configuration environment variables from .env
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("archscout_api")


app = FastAPI(
    title="ArchScout API",
    description="FastAPI service to fetch and crawl cloud architecture topologies recursively.",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_router = APIRouter(prefix="/api")


@app.get("/")
async def root():
    return {
        "service": "ArchScout API",
        "status": "online",
        "docs": "/docs"
    }


@api_router.get("/architectures")
async def get_architectures(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search filter for title or use case")
):
    """Returns a lightweight summary list of architectures using MongoDB Projection with pagination."""
    try:
        architectures = []
        projection = {
            "title": 1,
            "use_case": 1,
            "timestamp": 1,
            "created_at": 1
        }

        filter_query = {}
        if search:
            regex = {"$regex": search, "$options": "i"}
            filter_query["$or"] = [
                {"title": regex},
                {"use_case": regex}
            ]

        total = await app.state.collection.count_documents(filter_query)
        skip = (page - 1) * limit

        async for doc in app.state.collection.find(filter_query, projection=projection).skip(skip).limit(limit):
            doc["id"] = str(doc.pop("_id"))
            architectures.append(doc)

        return {
            "items": architectures,
            "total": total,
            "page": page,
            "limit": limit,
            "has_more": (skip + len(architectures)) < total
        }
    except Exception as e:
        logger.error("Failed to retrieve architectures list: %s", e)
        raise HTTPException(status_code=500, detail="Database retrieval error")


@api_router.get("/architectures/{id}")
async def get_architecture_by_id(id: str):
    """Returns full unprojected architecture details by ObjectId."""
    try:
        object_id = ObjectId(id)
    except (InvalidId, TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Invalid architecture ID format")

    try:
        doc = await app.state.collection.find_one({"_id": object_id})
        if not doc:
            raise HTTPException(status_code=404, detail="Architecture not found")

        doc["id"] = str(doc.pop("_id"))
        return doc
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to retrieve architecture %s: %s", id, e)
        raise HTTPException(status_code=500, detail="Database query error")


@api_router.post("/scrape")
async def trigger_scrape(background_tasks: BackgroundTasks):
    """Triggers background architecture discovery using Gemini Google Search Grounding."""
    background_tasks.add_task(run_background_crawl)
    
    return {
        "status": "started",
        "message": "Architecture discovery process has started in the background using Gemini Google Search grounding."
    }


@api_router.post("/recommendations")
async def recommend_architecture(request: ArchitectureRequirements):
    """Recommends the best cloud architecture using a multi-stage MongoDB aggregation pipeline."""
    logger.info("Received recommendation request for use case: %s, scale: %s", request.use_case, request.scale)

    pipeline = build_recommendation_pipeline(request)

    try:
        cursor = app.state.collection.aggregate(pipeline)
        results = await cursor.to_list(length=1)

        if not results:
            return {
                "match_status": "no_candidates",
                "message": "No architectures currently stored in the database.",
                "recommendation": None
            }

        doc = results[0]
        doc["id"] = str(doc.pop("_id"))
        
        # Send top matched candidate to Gemini LLM to adapt to exact client requirements
        llm_adaptation = await adapt_architecture_with_llm(request, doc)

        return {
            "match_status": "success",
            "base_recommendation": doc,
            "llm_adaptation": llm_adaptation
        }
    except Exception as e:
        logger.error("Failed to execute architecture recommendation query: %s", e)
        raise HTTPException(status_code=500, detail=f"Database recommendation query error: {str(e)}")


app.include_router(api_router)




