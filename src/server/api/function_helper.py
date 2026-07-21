import os
import logging
import asyncio
from typing import Optional, List
from pydantic import BaseModel, Field, TypeAdapter

from google import genai
from google.genai import types
import json
from tenacity import retry, stop_after_attempt, wait_random_exponential, before_sleep_log
import random

from models.pydantic_models import (
    ArchitecturalStructure,
    MongoConfig,
    ArchitectureRequirements,
    ArchitectureAdaptation
)
from db.storage import MongoStorage
from prompts import (
    DOMAIN_CATEGORIES,
    TECH_STACK_COMBINATIONS,
    ARCHITECTURAL_PATTERNS,
    TARGET_SOURCE_TYPES,
    build_adaptation_prompt,
    build_discovery_prompt
)

logger = logging.getLogger("archscout_api.tasks")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")


@retry(
    wait=wait_random_exponential(min=1, max=10),
    stop=stop_after_attempt(3),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True
)
async def _call_gemini_with_retry(client, model: str, contents: str, config: types.GenerateContentConfig):
    """Executes a Gemini API call with random exponential backoff retries."""
    genai_client = getattr(client, "aio", client)
    return await genai_client.models.generate_content(model=model, contents=contents, config=config)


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

    prompt = build_adaptation_prompt(req, arch_summary)

    try:
        async with genai.Client(api_key=gemini_key).aio as client:
            config = types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ArchitectureAdaptation
            )
            response = await _call_gemini_with_retry(client, "gemini-3.5-flash", prompt, config)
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

    mongo_config = MongoConfig(uri=MONGO_URI)
    storage = MongoStorage(mongo_config)

    # Randomize search parameters across domain categories, tech stacks, patterns, and sources
    selected_domains = random.sample(DOMAIN_CATEGORIES, k=min(3, len(DOMAIN_CATEGORIES)))
    selected_tech_stack = random.choice(TECH_STACK_COMBINATIONS)
    selected_pattern = random.choice(ARCHITECTURAL_PATTERNS)
    selected_source_type = random.choice(TARGET_SOURCE_TYPES)

    logger.info(
        "Dynamic search configuration selected:\n Domains: %s\n Pattern: %s\n Tech Stack: %s\n Source: %s",
        [d.split(' (')[0] for d in selected_domains],
        selected_pattern,
        selected_tech_stack,
        selected_source_type
    )

    prompt = build_discovery_prompt(
        selected_domains=selected_domains,
        selected_tech_stack=selected_tech_stack,
        selected_pattern=selected_pattern,
        selected_source_type=selected_source_type
    )

    try:
        async with genai.Client(api_key=gemini_key).aio as client:
            config = types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())],
                response_mime_type="application/json",
                response_schema=list[ArchitecturalStructure],
            )
            response = await _call_gemini_with_retry(client, "gemini-3.5-flash", prompt, config)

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

        saved_count = 0
        for structure in architectures:
            item_url = structure.source_url or fallback_source_url
            saved = await storage.save_if_unique(structure, item_url)
            if saved:
                saved_count += 1

        logger.info("Batch discovery completed: Saved %d/%d unique grounded architectures to MongoDB.", saved_count, len(architectures))

    except Exception as e:
        logger.exception("Background architecture discovery task failed: %s", e)


