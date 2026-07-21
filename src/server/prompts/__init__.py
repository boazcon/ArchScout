from .domains import (
    DOMAIN_CATEGORIES,
    TECH_STACK_COMBINATIONS,
    ARCHITECTURAL_PATTERNS,
    TARGET_SOURCE_TYPES
)
from .templates import build_adaptation_prompt, build_discovery_prompt

__all__ = [
    "DOMAIN_CATEGORIES",
    "TECH_STACK_COMBINATIONS",
    "ARCHITECTURAL_PATTERNS",
    "TARGET_SOURCE_TYPES",
    "build_adaptation_prompt",
    "build_discovery_prompt"
]
