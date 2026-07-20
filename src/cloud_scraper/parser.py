import re
import logging
from typing import Optional
from bs4 import BeautifulSoup

from .models import ScraperConfig

logger = logging.getLogger(__name__)

class HTMLParser:
    """Aggressively parses and cleans HTML content, extracting minimal plain text."""

    def __init__(self, config: ScraperConfig):
        self.config = config

    def extract_clean_text(self, html_content: str) -> str:
        """
        Parses HTML, removes all disallowed/irrelevant tags, and normalizes the text content.
        
        Args:
            html_content: The raw HTML string fetched from the URL.
            
        Returns:
            A cleaned, raw text body suitable for LLM or keyword processing.
        """
        text, _, _ = self.extract_clean_text_and_images(html_content)
        return text

    def extract_clean_text_and_images(self, html_content: str, base_url: Optional[str] = None) -> tuple[str, list[str], list[str]]:
        """
        Parses HTML, extracts diagram image URLs, removes disallowed tags, and normalizes text.
        
        Returns:
            A tuple of (cleaned_text, list_of_diagram_urls, list_of_discovered_links).
        """
        if not html_content.strip():
            logger.warning("Empty HTML content received for parsing.")
            return "", [], []

        soup = BeautifulSoup(html_content, "html.parser")

        # Step 1: Extract content image URLs and links before decomposing disallowed tags
        extracted_images = self._extract_content_images(soup)

        extracted_links = []
        if base_url:
            extracted_links = self._extract_links(soup, base_url)

        # Step 2: Decompose (remove entirely) all unwanted elements from the parse tree
        removed_count = 0
        for tag_name in self.config.disallowed_tags:
            elements = soup.find_all(tag_name)
            for element in elements:
                element.decompose()
                removed_count += 1

        logger.debug("Removed %d unwanted elements from HTML tree.", removed_count)

        # Step 3: Extract text using a newline as separator to preserve element division
        raw_text = soup.get_text(separator="\n")

        # Perform aggressive text cleaning:
        cleaned_lines = []
        for line in raw_text.splitlines():
            # Strip leading/trailing spaces/tabs on each line
            stripped_line = line.strip()
            
            # Skip empty lines
            if not stripped_line:
                continue
                
            # Replace multiple inline spaces/tabs with a single space
            collapsed_line = re.sub(r"[ \t]+", " ", stripped_line)
            cleaned_lines.append(collapsed_line)

        # Join the lines with a single newline
        cleaned_text = "\n".join(cleaned_lines)

        # Append extracted diagrams to the end of the text body for easy reading
        if extracted_images:
            cleaned_text += "\n\n--- EXTRACTED DIAGRAMS ---\n"
            for idx, img_url in enumerate(extracted_images):
                cleaned_text += f"[Diagram {idx+1}]: {img_url}\n"

        logger.info("Raw HTML length: %d chars -> Cleaned Text length: %d chars (Extracted %d diagrams, %d links)", 
                    len(html_content), len(cleaned_text), len(extracted_images), len(extracted_links))
        
        return cleaned_text, extracted_images, extracted_links

    def _extract_content_images(self, soup: BeautifulSoup) -> list[str]:
        """Extracts and cleans content-related (e.g. diagrams) image URLs from the HTML soup."""
        image_urls = []

        # Find picture tags (used by Medium for responsive lazy loaded images)
        for pic in soup.find_all("picture"):
            best_url = None
            sources = pic.find_all("source")
            for src in sources:
                srcset = src.get("srcset")
                if srcset:
                    # srcset format: "url1 640w, url2 720w, url3 1000w"
                    parts = [p.strip() for p in srcset.split(",") if p.strip()]
                    if parts:
                        # Grab the largest resolution image URL (usually the last one)
                        last_part = parts[-1].split(" ")[0]
                        best_url = last_part
            
            # Fallback to internal img tag if source isn't found
            if not best_url:
                img = pic.find("img")
                if img:
                    best_url = img.get("src") or img.get("data-src") or img.get("data-zoom-src")
            
            if best_url:
                cleaned_url = self._clean_url(best_url)
                if cleaned_url and self._is_content_image(pic, cleaned_url):
                    if cleaned_url not in image_urls:
                        image_urls.append(cleaned_url)

        # Also find standalone img tags
        for img in soup.find_all("img"):
            # Skip if already handled inside a picture element
            if img.parent and img.parent.name == "picture":
                continue
                
            src = img.get("src") or img.get("data-src") or img.get("data-zoom-src")
            if src:
                cleaned_url = self._clean_url(src)
                if cleaned_url and self._is_content_image(img, cleaned_url):
                    if cleaned_url not in image_urls:
                        image_urls.append(cleaned_url)

        return image_urls

    def _clean_url(self, url: str) -> str:
        """Unwraps proxied Google Translate URLs to extract original image sources."""
        import urllib.parse
        if "translate.google.com" in url:
            try:
                parsed = urllib.parse.urlparse(url)
                query = urllib.parse.parse_qs(parsed.query)
                u_param = query.get("u")
                if u_param:
                    return u_param[0]
            except Exception:
                pass
        return url

    def _is_content_image(self, tag, url: str) -> bool:
        """Filters out non-architectural/noise images (avatars, logos, tracking pixels)."""
        url_lower = url.lower()
        
        # Filter out obvious UI / non-content domains or terms
        blacklist = ["avatar", "logo", "profile", "authorPhoto", "badge", "icon", "pixel"]
        for term in blacklist:
            if term in url_lower:
                return False
                
        # Filter based on attributes of the tag
        attrs_str = str(tag.attrs).lower()
        for term in blacklist:
            if term in attrs_str:
                return False

        # Filter out tiny images if sizing metadata is present
        width = tag.get("width")
        height = tag.get("height")
        try:
            if width and int(width) < 100:
                return False
            if height and int(height) < 100:
                return False
        except ValueError:
            pass

        return True

    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> list[str]:
        """Extracts and resolves absolute internal/external links from the HTML tree."""
        from urllib.parse import urljoin, urlparse
        links = []
        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
                continue
            try:
                # Resolve relative URL
                absolute_url = urljoin(base_url, href)
                # Remove fragment
                parsed = urlparse(absolute_url)
                # Only keep HTTP/HTTPS links
                if parsed.scheme in ("http", "https"):
                    cleaned_url = parsed._replace(fragment="").geturl()
                    if cleaned_url not in links:
                        links.append(cleaned_url)
            except Exception:
                pass
        return links
