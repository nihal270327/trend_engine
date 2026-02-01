"""
Configuration, enums, and exceptions for Trend Engine.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


# ============== ENUMS ==============

class Resolution(Enum):
    COUNTRY = "COUNTRY"
    REGION = "REGION"
    CITY = "CITY"
    DMA = "DMA"


class GoogleProperty(Enum):
    WEB = ""
    IMAGES = "images"
    NEWS = "news"
    YOUTUBE = "youtube"
    SHOPPING = "froogle"


class MarketType(Enum):
    STOCKS = "stocks"
    CRYPTO = "crypto"
    FOREX = "forex"
    INDICES = "indices"


class NewsCategory(Enum):
    GENERAL = "general"
    BUSINESS = "business"
    TECHNOLOGY = "technology"
    SCIENCE = "science"
    HEALTH = "health"
    SPORTS = "sports"
    ENTERTAINMENT = "entertainment"


# ============== CONFIGURATION ==============

@dataclass
class TrendConfig:
    """Configuration for TrendEngine."""
    # General
    hl: str = "en-US"
    tz: int = 360
    timeout: tuple[int, int] = (10, 25)
    retries: int = 3
    backoff_factor: float = 1.0
    initial_delay: float = 2.0
    max_delay: float = 60.0
    demo_mode: bool = False
    use_emoji: bool = True
    cache_ttl: int = 300
    max_keywords: int = 5

    # Reddit (optional - for authenticated access)
    reddit_client_id: str = ""
    reddit_client_secret: str = ""
    reddit_user_agent: str = "TrendEngine/4.0"

    # NewsAPI (optional)
    newsapi_key: str = ""

    # YouTube API (optional)
    youtube_api_key: str = ""

    # GitHub token (optional)
    github_token: str = ""

    # Product Hunt (optional)
    producthunt_token: str = ""


@dataclass
class CacheEntry:
    """Cache entry with timestamp."""
    data: Any
    timestamp: float = field(default_factory=time.time)

    def is_expired(self, ttl: int) -> bool:
        return (time.time() - self.timestamp) > ttl


# ============== EXCEPTIONS ==============

class TrendEngineError(Exception):
    """Base exception for TrendEngine."""
    pass


class RateLimitError(TrendEngineError):
    """Raised when API rate limit is hit."""
    pass


class ValidationError(TrendEngineError):
    """Raised when input validation fails."""
    pass


class APIError(TrendEngineError):
    """Raised when an API request fails."""
    pass
