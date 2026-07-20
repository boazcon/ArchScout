import os
import logging
import asyncio
from typing import Optional, List
from pydantic import BaseModel, Field

from google import genai
from google.genai import types
import json

from src.cloud_scraper import (
    CloudArchitecturePipeline,
    SiteCrawler,
    LLMConfig,
    LLMProvider,
    MongoConfig
)
from .models import ArchitectureRequirements, ArchitectureAdaptation

logger = logging.getLogger("archscout_api.tasks")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")


async def adapt_architecture_with_llm(req: ArchitectureRequirements, architecture_doc: dict) -> dict:
    """Sends the top MongoDB architecture candidate to Gemini LLM to adapt it specifically to client requirements."""
    gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not gemini_key:
        logger.warning("Gemini API key is missing. Returning un-adapted architecture.")
        return {
            "confidence_score": 0.5,
            "relevance_explanation": "Gemini API key is missing. Returning raw base architecture without LLM adaptation.",
            "tailored_adaptations": []
        }

    title = architecture_doc.get("title")
    use_case = architecture_doc.get("use_case")
    description = architecture_doc.get("description", "")
    components = [c.get("name") for c in architecture_doc.get("components", [])] if isinstance(architecture_doc.get("components"), list) else []
    topology_nodes = [n.get("name") for n in architecture_doc.get("topology", {}).get("nodes", [])] if isinstance(architecture_doc.get("topology"), dict) else []

    arch_summary = f"""Title: {title}
Use Case: {use_case}
Description: {description}
Components: {', '.join(components)}
Topology Nodes: {', '.join(topology_nodes)}"""

    prompt = f"""You are an expert cloud solutions architect.

Client Requirements:
- Use Case: {req.use_case}
- Scale: {req.scale}
- Traffic Pattern: {req.traffic_pattern}
- Latency Sensitivity: {req.latency_sensitivity}
- Processing Style: {req.processing_style}
- Data Intensity: {req.data_intensity}
- Availability Requirement: {req.availability_requirement}
- Ops Preference: {req.ops_preference}
- Budget Sensitivity: {req.budget_sensitivity}

Base Architecture Selected from Database:
{arch_summary}

Task:
Analyze the base architecture selected from the database and explain how to adapt it to fit the client's specific requirements.
Highlight what matches well, assign a confidence score (0.0 to 1.0), and list concrete step-by-step adaptations, component additions, or configuration changes needed.
"""

    try:
        client = genai.Client(api_key=gemini_key)
        response = await asyncio.to_thread(
            client.models.generate_content,
            model="gemini-3.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ArchitectureAdaptation
            )
        )
        return json.loads(response.text)
    except Exception as e:
        logger.exception("Failed to adapt architecture via Gemini: %s", e)
        return {
            "confidence_score": 0.5,
            "relevance_explanation": f"LLM adaptation call failed: {e}",
            "tailored_adaptations": []
        }


# --- Background Crawl Task ---

async def run_background_crawl(url: str, max_depth: int, max_pages: int):
    """Executes a site-wide crawl task in the background."""
    logger.info("Starting background crawl task for seed URL: %s (max_depth=%d, max_pages=%d)", 
                url, max_depth, max_pages)
    
    # Resolve Gemini API Key
    gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not gemini_key:
        logger.error("Gemini API key is missing. Cannot perform background crawl.")
        return
    
    llm_config = LLMConfig(
        provider=LLMProvider.GEMINI,
        api_key=gemini_key,
        model_name="gemini-3.5-flash"
    )

    mongo_config = MongoConfig(uri=MONGO_URI)
    
    pipeline = CloudArchitecturePipeline()
    crawler = SiteCrawler(
        pipeline=pipeline,
        max_depth=max_depth,
        max_pages=max_pages
    )
    
    try:
        await crawler.crawl(url, llm_config=llm_config, mongo_config=mongo_config)
        logger.info("Background crawl task finished successfully for seed URL: %s", url)
    except Exception as e:
        logger.exception("Background crawl task failed for seed URL %s: %s", url, e)



