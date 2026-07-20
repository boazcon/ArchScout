import asyncio
import logging
import re
from urllib.parse import urlparse
from typing import Set, List, Optional

from .models import PipelineResult, LLMConfig, MongoConfig
from .pipeline import CloudArchitecturePipeline

logger = logging.getLogger(__name__)

class SiteCrawler:
    """Recursively crawls a website starting from a seed URL and extracts architecture details."""

    def __init__(
        self,
        pipeline: CloudArchitecturePipeline,
        max_depth: int = 3,
        max_pages: int = 100,
        allowed_domains: Optional[List[str]] = None,
        url_patterns: Optional[List[str]] = None,
        exclude_patterns: Optional[List[str]] = None
    ):
        self.pipeline = pipeline
        self.max_depth = max_depth
        self.max_pages = max_pages
        self.allowed_domains = allowed_domains or []
        self.url_patterns = [re.compile(p) for p in (url_patterns or [])]
        self.exclude_patterns = [re.compile(p) for p in (exclude_patterns or [
            r"\.(pdf|zip|tar|gz|exe|dmg|jpg|png|jpeg|gif|svg|mp4|avi|mp3|wav|json|xml|csv)$",
            r"(login|signup|signin|logout|cart|checkout|privacy-policy|terms-of-service)"
        ])]
        self.visited: Set[str] = set()

    def _should_crawl(self, url: str, seed_domain: str) -> bool:
        """Determines if a URL should be crawled based on domain and regex patterns."""
        try:
            parsed = urlparse(url)
            # Check domain
            domain = parsed.netloc.lower()
            allowed_domains = self.allowed_domains if self.allowed_domains else [seed_domain]
            if not any(domain == d or domain.endswith("." + d) for d in allowed_domains):
                return False
            
            # Check exclude patterns
            for pattern in self.exclude_patterns:
                if pattern.search(url):
                    return False
            
            # Check include patterns (only if defined)
            if self.url_patterns:
                matched = False
                for pattern in self.url_patterns:
                    if pattern.search(url):
                        matched = True
                        break
                if not matched:
                    return False
            
            return True
        except Exception:
            return False

    async def crawl(
        self,
        seed_url: str,
        llm_config: Optional[LLMConfig] = None,
        mongo_config: Optional[MongoConfig] = None
    ) -> List[PipelineResult]:
        """Performs BFS crawling starting from the seed URL up to max_depth and max_pages."""
        logger.info("Starting site crawl from seed: %s (max_depth=%d, max_pages=%d)", 
                    seed_url, self.max_depth, self.max_pages)
        
        parsed_seed = urlparse(seed_url)
        seed_domain = parsed_seed.netloc.lower()

        # Queue contains tuples of (url, current_depth)
        queue = asyncio.Queue()
        await queue.put((seed_url, 0))
        
        results = []
        
        # Concurrency limit is determined by the pipeline configuration
        num_workers = self.pipeline.scraper_config.concurrency_limit
        active_tasks = 0
        lock = asyncio.Lock()

        async def worker():
            nonlocal active_tasks
            try:
                while True:
                    url, depth = await queue.get()
                    
                    async with lock:
                        if url in self.visited or len(results) >= self.max_pages:
                            continue
                        self.visited.add(url)
                        active_tasks += 1

                    try:
                        logger.info("Crawling page %d/%d (depth %d): %s", 
                                    len(self.visited), self.max_pages, depth, url)
                        
                        # Request link extraction only if we haven't reached max depth yet
                        should_extract_links = depth < self.max_depth
                        
                        result = await self.pipeline.run(
                            url,
                            llm_config=llm_config,
                            mongo_config=mongo_config,
                            extract_links=should_extract_links
                        )
                        
                        async with lock:
                            results.append(result)
                        
                        # Enqueue new links only if we haven't reached limits
                        if should_extract_links and len(results) < self.max_pages:
                            if result.discovered_links:
                                for link in result.discovered_links:
                                    async with lock:
                                        if link not in self.visited:
                                            if self._should_crawl(link, seed_domain):
                                                await queue.put((link, depth + 1))
                    except Exception as e:
                        logger.error("Error crawling %s: %s", url, e)
                    finally:
                        async with lock:
                            active_tasks -= 1
            except asyncio.CancelledError:
                pass

        workers = [asyncio.create_task(worker()) for _ in range(num_workers)]
        
        # Monitor crawl progress and stop when max pages is reached or no items remain
        while True:
            async with lock:
                if len(results) >= self.max_pages:
                    break
                if queue.empty() and active_tasks == 0:
                    break
            await asyncio.sleep(0.1)
        
        # Clean up workers
        for w in workers:
            w.cancel()
        await asyncio.gather(*workers, return_exceptions=True)
        
        logger.info("Site crawl completed. Processed %d pages, found %d architectures.", 
                    len(results), sum(1 for r in results if r.is_passed))
        return results
