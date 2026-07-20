import asyncio
import logging
from typing import Optional

from .models import (
    ScraperConfig,
    FilterConfig,
    FilterResult,
    ScrapingMetrics,
    PipelineResult,
    LLMConfig,
    MongoConfig
)
from .crawler import AsyncCrawler
from .parser import HTMLParser
from .filter import HeuristicFilter
from .processor import ArchitectureExtractor
from .storage import MongoStorage

logger = logging.getLogger(__name__)

class CloudArchitecturePipeline:
    """Orchestrates the entire Scraping, Parsing, and Heuristic Filtering pipeline."""

    def __init__(
        self,
        scraper_config: Optional[ScraperConfig] = None,
        filter_config: Optional[FilterConfig] = None
    ):
        self.scraper_config = scraper_config or ScraperConfig()
        self.filter_config = filter_config or FilterConfig()
        
        self.crawler = AsyncCrawler(self.scraper_config)
        self.parser = HTMLParser(self.scraper_config)
        self.filter = HeuristicFilter(self.filter_config)
        
        # Concurrency control semaphore shared across run calls on this instance
        self.semaphore = asyncio.Semaphore(self.scraper_config.concurrency_limit)

    async def run(
        self,
        url: str,
        llm_config: Optional[LLMConfig] = None,
        mongo_config: Optional[MongoConfig] = None,
        extract_links: bool = False
    ) -> PipelineResult:
        """
        Runs the full scraper and parser pipeline sequentially for a URL.
        
        Args:
            url: The target website URL.
            llm_config: Optional configuration to perform structured LLM extraction.
            mongo_config: Optional configuration to persist structured results to MongoDB.
            
        Returns:
            A PipelineResult object.
            
        Raises:
            httpx.HTTPError: If the URL fails to resolve/fetch after retries.
            Exception: For any parsing or unexpected execution errors.
        """
        logger.info("Starting Cloud Architecture Pipeline for: %s", url)

        # Enforce concurrency limits and request pacing
        async with self.semaphore:
            if self.scraper_config.request_delay_seconds > 0:
                logger.info("Applying rate limit delay: sleeping for %.1f seconds...", 
                            self.scraper_config.request_delay_seconds)
                await asyncio.sleep(self.scraper_config.request_delay_seconds)

            # Step 1: Scraping HTML Content
            raw_html = await self.crawler.fetch_html(url)
        
        raw_html_len = len(raw_html)

        # Step 2: Aggressive Cleaning & Diagram/Image/Link Extraction
        base_url = url if extract_links else None
        cleaned_text, extracted_images, discovered_links = self.parser.extract_clean_text_and_images(raw_html, base_url)
        cleaned_text_len = len(cleaned_text)

        # Compute scraping efficiency metrics
        reduction = 1.0 - (cleaned_text_len / raw_html_len) if raw_html_len > 0 else 0.0
        metrics = ScrapingMetrics(
            raw_html_length=raw_html_len,
            cleaned_text_length=cleaned_text_len,
            reduction_ratio=round(reduction * 100, 2)
        )

        # Step 3: Heuristics Pre-Filtering
        filter_details = self.filter.evaluate(cleaned_text)

        if not filter_details.is_passed:
            logger.warning(
                "Pipeline execution aborted for URL: %s. Heuristic threshold not met.", 
                url
            )
            return PipelineResult(
                url=url,
                is_passed=False,
                metrics=metrics,
                filter_details=filter_details,
                cleaned_text=None,
                extracted_images=extracted_images,
                discovered_links=discovered_links,
                architecture_details=None,
                is_saved_to_db=None
            )

        # Step 4: Optional Structured LLM Extraction
        architecture_details = None
        if llm_config is not None:
            logger.info("Executing structured LLM extraction stage for: %s", url)
            try:
                extractor = ArchitectureExtractor(llm_config)
                # Run the blocking LLM call in a background thread to keep event loop responsive
                architecture_details = await asyncio.to_thread(extractor.extract, cleaned_text)
            except Exception as e:
                logger.error("Structured LLM extraction failed for URL %s: %s", url, e)

        # Step 5: Optional MongoDB Storage
        is_saved_to_db = None
        if mongo_config is not None and architecture_details is not None:
            logger.info("Executing MongoDB storage stage for: %s", url)
            try:
                storage = MongoStorage(mongo_config)
                is_saved_to_db = await storage.save_if_unique(architecture_details, url)
            except Exception as e:
                logger.error("MongoDB storage failed for URL %s: %s", url, e)

        logger.info(
            "Pipeline successfully completed for URL: %s. Document passed filter checks.", 
            url
        )
        return PipelineResult(
            url=url,
            is_passed=True,
            metrics=metrics,
            filter_details=filter_details,
            cleaned_text=cleaned_text,
            extracted_images=extracted_images,
            discovered_links=discovered_links,
            architecture_details=architecture_details,
            is_saved_to_db=is_saved_to_db
        )
