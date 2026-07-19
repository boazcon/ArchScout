import asyncio
import logging
import os
import sys
from typing import List

from src.cloud_scraper import (
    CloudArchitecturePipeline,
    LLMConfig,
    LLMProvider,
    MongoConfig
)

# Setup logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout
)
logger = logging.getLogger("scraper_cli")


async def run_multiple_urls(urls: List[str]):
    """Scrapes, parses, and extracts architecture topology for multiple URLs concurrently."""
    # Resolve LLM configuration from environment variables if present
    llm_config = None
    gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    if gemini_key:
        llm_config = LLMConfig(
            provider=LLMProvider.GEMINI,
            api_key=gemini_key,
            model_name="gemini-2.5-flash"
        )
        logger.info("Found Gemini API key. Enabling live structured architecture extraction stage.")
    elif openai_key:
        llm_config = LLMConfig(
            provider=LLMProvider.OPENAI,
            api_key=openai_key,
            model_name="gpt-4o-mini"
        )
        logger.info("Found OpenAI API key. Enabling live structured architecture extraction stage.")
    else:
        # Fallback to local MOCK provider so the user can see the full structured output format
        llm_config = LLMConfig(
            provider=LLMProvider.MOCK,
            api_key="mock",
            model_name="mock"
        )
        logger.info("No LLM API keys detected. Falling back to local MOCK extraction mode for demo/testing.")

    # Configure MongoDB storage (connects to local docker-compose instance by default)
    mongo_config = MongoConfig(
        uri=os.getenv("MONGO_URI", "mongodb://localhost:27017")
    )

    logger.info("Initializing pipeline for %d URLs...", len(urls))
    pipeline = CloudArchitecturePipeline()

    # Launch all pipeline tasks concurrently
    tasks = [pipeline.run(url, llm_config=llm_config, mongo_config=mongo_config) for url in urls]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    for url, result in zip(urls, results):
        print("\n" + "=" * 80)
        print(f"Pipeline Result for: {url}")
        print("=" * 80)

        if isinstance(result, Exception):
            logger.error("Failed to process '%s': %s", url, result)
            print(f"Execution Error: {result}")
            continue

        print(result.model_dump_json(indent=2))

        if result.is_passed and result.cleaned_text:
            print("\n" + "=" * 80)
            print("Extracted Cleaned Text Preview (first 1000 chars):")
            print("=" * 80)
            print(result.cleaned_text[:1000])
            if len(result.cleaned_text) > 1000:
                print("... [TRUNCATED] ...")


if __name__ == "__main__":
    # Define your list of URLs to scrape here
    urls_to_scrape = [
        "https://farzanaafrintisha.medium.com/basics-of-aws-architecture-diagram-278563b9cfd1",
    ]

    asyncio.run(run_multiple_urls(urls_to_scrape))
