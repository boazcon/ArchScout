import re
import logging
from typing import Dict, Tuple

from .models import FilterConfig, FilterResult

logger = logging.getLogger(__name__)

class HeuristicFilter:
    """Performs fast and cost-effective local keyword-matching heuristics on text."""

    def __init__(self, config: FilterConfig):
        self.config = config
        self._patterns = self._compile_patterns()

    def _compile_patterns(self) -> Dict[str, re.Pattern]:
        """Pre-compiles regex patterns for all configured keywords with word boundaries."""
        flags = re.IGNORECASE if not self.config.case_sensitive else 0
        patterns = {}
        for keyword in self.config.keywords:
            # Use word boundaries (\b) to avoid partial matches (e.g., 'S3' matching inside 'has3')
            pattern_str = rf"\b{re.escape(keyword)}\b"
            patterns[keyword] = re.compile(pattern_str, flags)
        return patterns

    def evaluate(self, text: str) -> FilterResult:
        """
        Analyzes the text to see if it meets the cloud architecture keyword thresholds.
        
        Args:
            text: Cleaned text to evaluate.
            
        Returns:
            A FilterResult model containing match metrics and the final decision.
        """
        matched_keywords = {}
        total_match_count = 0

        # Check each compiled keyword pattern
        for keyword, pattern in self._patterns.items():
            matches = pattern.findall(text)
            count = len(matches)
            if count > 0:
                matched_keywords[keyword] = count
                total_match_count += count

        unique_keyword_count = len(matched_keywords)

        # Check if the metrics meet configured thresholds
        passed_unique = unique_keyword_count >= self.config.min_unique_keywords
        passed_total = total_match_count >= self.config.min_total_matches
        is_passed = passed_unique and passed_total

        logger.info(
            "Filter Evaluation: Passed=%s (Unique Match Count: %d/%d, Total Match Count: %d/%d)",
            is_passed,
            unique_keyword_count,
            self.config.min_unique_keywords,
            total_match_count,
            self.config.min_total_matches
        )
        
        if matched_keywords:
            logger.debug("Matched keywords: %s", matched_keywords)

        return FilterResult(
            is_passed=is_passed,
            unique_keyword_count=unique_keyword_count,
            total_match_count=total_match_count,
            matched_keywords=matched_keywords
        )
