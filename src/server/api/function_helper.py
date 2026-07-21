import os
import logging
import asyncio
from typing import Optional, List
from pydantic import BaseModel, Field, TypeAdapter

from google import genai
from google.genai import types
import json

from models.pydantic_models import (
    ArchitecturalStructure,
    MongoConfig,
    ArchitectureRequirements,
    ArchitectureAdaptation
)
from db.storage import MongoStorage

logger = logging.getLogger("archscout_api.tasks")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")


async def adapt_architecture_with_llm(req: ArchitectureRequirements, architecture_doc: dict) -> dict:
    """Sends the top MongoDB architecture candidate to Gemini LLM to adapt it specifically to client requirements."""
    gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not gemini_key:
        logger.warning("Gemini API key is missing. Returning un-adapted architecture.")
        return {
            "confidence_score": None,
            "relevance_explanation": "Gemini API key is missing. Returning raw base architecture without LLM adaptation.",
            "tailored_adaptations": [],
            "adapted_architecture": None
        }

    title = architecture_doc.get("title")
    use_case = architecture_doc.get("use_case")
    description = architecture_doc.get("description", "")
    aws_services = architecture_doc.get("aws_services", [])
    topology = architecture_doc.get("topology", {})

    arch_summary = f"""Title: {title}
Use Case: {use_case}
Description: {description}
AWS Services: {', '.join(aws_services) if isinstance(aws_services, list) else ''}
Raw Topology JSON: {json.dumps(topology)}"""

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
1. Analyze the base architecture selected from the database and explain how to adapt it to fit the client's specific requirements.
2. Assign a confidence score (0.0 to 1.0) and list step-by-step adaptations needed.
3. Construct a fully customized `adapted_architecture` JSON object containing the complete updated title, parameters matching the client requirements, updated list of AWS services, description, AND the complete updated topology (`nodes` and `edges`) reflecting all recommended modifications.
"""

    try:
        client = genai.Client(api_key=gemini_key)
        response = await client.aio.models.generate_content(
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
            "confidence_score": None,
            "relevance_explanation": f"LLM adaptation call failed: {e}",
            "tailored_adaptations": [],
            "adapted_architecture": None
        }



# --- Background Architecture Discovery Task ---

async def run_background_crawl():
    """Executes a Google Search grounded architecture discovery task in the background for 10 distinct architectures."""
    logger.info("Starting background architecture discovery via Gemini Google Search grounding for 10 architectures...")
    
    gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not gemini_key:
        logger.error("Gemini API key is missing. Cannot perform background search.")
        return

    prompt = (
        "Search the web using Google Search for 10 distinct, well-documented cloud architecture patterns on AWS covering diverse domains "
        "(e.g., event-driven data pipelines, e-commerce microservices, real-time analytics, serverless APIs, media streaming/transcoding, IoT ingestion, ML inference, data lakehouse, high-availability web applications, and batch processing).\n"
        "For each architecture identified from authoritative sources, extract its complete architectural specification into the requested JSON list schema. "
        "Ensure you accurately identify all AWS services, processing styles, scale/workload parameters, topological node connections, AND the exact source_url (the real authoritative web link or documentation URL where the architecture was found) for each of the 10 architectures."
    )

    try:
        client = genai.Client(api_key=gemini_key)
        response = await client.aio.models.generate_content(
            model="gemini-3.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())],
                response_mime_type="application/json",
                response_schema=list[ArchitecturalStructure],
            )
        )

        if not response.text:
            logger.error("Gemini Google Search grounding returned empty text response.")
            return

        architectures = TypeAdapter(list[ArchitecturalStructure]).validate_json(response.text)

        # Extract top source URL from grounding metadata if available as fallback
        fallback_source_url = "google_search_grounding"
        try:
            candidates = getattr(response, "candidates", None)
            if candidates and len(candidates) > 0:
                g_meta = getattr(candidates[0], "grounding_metadata", None)
                if g_meta and hasattr(g_meta, "grounding_chunks") and g_meta.grounding_chunks:
                    for chunk in g_meta.grounding_chunks:
                        web = getattr(chunk, "web", None)
                        if web and hasattr(web, "uri") and web.uri:
                            fallback_source_url = web.uri
                            break
        except Exception as url_err:
            logger.warning("Could not extract grounding URL from metadata: %s", url_err)

        mongo_config = MongoConfig(uri=MONGO_URI)
        storage = MongoStorage(mongo_config)

        saved_count = 0
        for structure in architectures:
            item_url = structure.source_url or fallback_source_url
            saved = await storage.save_if_unique(structure, item_url)
            if saved:
                saved_count += 1

        logger.info("Batch discovery completed: Saved %d/%d unique grounded architectures to MongoDB.", saved_count, len(architectures))

    except Exception as e:
        logger.exception("Background architecture discovery task failed: %s", e)

