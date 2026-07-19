import logging
from typing import Callable
import httpx
from tenacity import AsyncRetrying, stop_after_attempt, wait_exponential, retry_if_exception

from .models import ScraperConfig

logger = logging.getLogger(__name__)

def _should_retry_exception(exception: Exception) -> bool:
    """Helper to determine if request failure warrants a retry."""
    if isinstance(exception, (httpx.TimeoutException, httpx.NetworkError)):
        logger.warning("Network or timeout error occurred. Retrying... Exception: %s", exception)
        return True
    
    if isinstance(exception, httpx.HTTPStatusError):
        status_code = exception.response.status_code
        # Retry on rate limiting (429), forbidden bot blocks (403), or transient server errors (5xx)
        if status_code in (403, 429) or status_code >= 500:
            logger.warning("HTTP status %d received. Retrying...", status_code)
            return True
            
    return False

class AsyncCrawler:
    """Handles asynchronous fetching of raw HTML from a target URL with robust retries."""

    def __init__(self, config: ScraperConfig):
        self.config = config

    async def fetch_html(self, url: str) -> str:
        """
        Fetches the HTML content of the given URL.
        
        Args:
            url: Target URL to fetch.
            
        Returns:
            The raw HTML content as string.
            
        Raises:
            httpx.HTTPStatusError: For permanent client errors or if retries are exhausted.
            httpx.HTTPError: For generic HTTP/connection errors when retries are exhausted.
        """
        import urllib.parse
        
        # Prepare browser-like headers to minimize Cloudflare triggers
        headers = {
            "User-Agent": self.config.user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }
        
        # Configure tenacity programmatic retrier using instance configuration
        retrier = AsyncRetrying(
            stop=stop_after_attempt(self.config.max_retries),
            wait=wait_exponential(
                multiplier=1.0,
                min=1.0,
                max=float(self.config.retry_backoff_factor ** self.config.max_retries)
            ),
            retry=retry_if_exception(_should_retry_exception),
            reraise=True
        )
        
        current_url = url
        is_using_proxy = False
        
        async with httpx.AsyncClient(
            follow_redirects=self.config.follow_redirects,
            verify=True
        ) as client:
            async for attempt in retrier:
                with attempt:
                    attempt_num = attempt.retry_state.attempt_number
                    
                    # If this is a retry attempt, route via Google Translate proxy to bypass Cloudflare
                    if attempt_num > 1 and not is_using_proxy:
                        encoded_url = urllib.parse.quote(url)
                        current_url = f"https://translate.google.com/translate?sl=auto&tl=en&u={encoded_url}"
                        is_using_proxy = True
                        logger.info("Switching to Google Translate proxy to bypass bot detection for: %s", url)
                    
                    logger.info("Fetching URL (attempt %d/%d): %s", 
                                attempt_num, 
                                self.config.max_retries, 
                                current_url)
                    
                    response = await client.get(
                        current_url,
                        headers=headers,
                        timeout=self.config.timeout_seconds
                    )
                    # This will raise HTTPStatusError if the response has an error status (4xx or 5xx)
                    response.raise_for_status()
                    
                    logger.info("Successfully fetched content from %s", url)
                    return response.text
            
        # Fallback if somehow loop exits without returning/raising
        raise httpx.HTTPError("Failed to fetch HTML due to unexpected retry exhaustion.")
