import logging

from dotenv import load_dotenv
from fastapi import FastAPI, BackgroundTasks, HTTPException

from src.server.models import ScrapeRequest, ArchitectureRequirements
from src.server.tasks import run_background_crawl, adapt_architecture_with_llm
from src.server.database import lifespan
from src.server.queries import build_recommendation_pipeline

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

@app.get("/")
async def root():
    return {
        "service": "ArchScout API",
        "status": "online",
        "docs": "/docs"
    }


@app.get("/architectures")
async def get_architectures():
    """Returns all data from MongoDB, including metadata and timestamps."""
    try:
        architectures = []
        async for doc in app.state.collection.find():
            # Convert ObjectId to string for clean serialization
            doc["id"] = str(doc.pop("_id"))
            architectures.append(doc)
        return architectures
    except Exception as e:
        logger.error("Failed to retrieve architectures: %s", e)
        raise HTTPException(status_code=500, detail="Database retrieval error")


@app.post("/scrape")
async def trigger_scrape(request: ScrapeRequest, background_tasks: BackgroundTasks):
    """Triggers a background site crawl for the provided seed URL."""
    url_str = str(request.url)
    
    # Queue the crawling task in the background
    background_tasks.add_task(
        run_background_crawl, 
        url_str, 
        request.max_depth, 
        request.max_pages
    )
    
    return {
        "status": "started",
        "message": f"Crawling process has started in the background for seed URL: {url_str}",
        "config": {
            "max_depth": request.max_depth,
            "max_pages": request.max_pages
        }
    }





@app.post("/recommendations")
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



