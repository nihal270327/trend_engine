"""
Trend Engine - Multi-source trend data aggregation.

A comprehensive tool for fetching and analyzing trending data from multiple sources:
- Market data (stocks, crypto, indices)
- News (Google News, Hacker News)
- Social media (Reddit, YouTube, TikTok)
- Tech/Developer (GitHub, Product Hunt)

Example usage:
    from trend_engine import TrendEngine, TrendConfig

    # Basic usage
    engine = TrendEngine()
    summary = engine.get_quick_summary()

    # With configuration
    config = TrendConfig(
        demo_mode=False,
        youtube_api_key='your-api-key',
        github_token='your-token'
    )
    engine = TrendEngine(config)

    # Get specific data
    crypto = engine.get_crypto_trends()
    news = engine.get_top_news()
    github = engine.get_github_trends(language='python')
"""

from .config import (
    TrendConfig,
    CacheEntry,
    Resolution,
    GoogleProperty,
    MarketType,
    NewsCategory,
    TrendEngineError,
    RateLimitError,
    ValidationError,
    APIError,
)

from .engine import TrendEngine, TrendReport

from .providers import (
    MarketTrends,
    NewsTrends,
    RedditTrends,
    YouTubeTrends,
    GitHubTrends,
    ProductHuntTrends,
    TikTokTrends,
    DemoDataProvider,
)

__version__ = '4.0.0'
__author__ = 'TrendEngine'

__all__ = [
    # Main classes
    'TrendEngine',
    'TrendConfig',
    'TrendReport',

    # Providers
    'MarketTrends',
    'NewsTrends',
    'RedditTrends',
    'YouTubeTrends',
    'GitHubTrends',
    'ProductHuntTrends',
    'TikTokTrends',
    'DemoDataProvider',

    # Config types
    'CacheEntry',
    'Resolution',
    'GoogleProperty',
    'MarketType',
    'NewsCategory',

    # Exceptions
    'TrendEngineError',
    'RateLimitError',
    'ValidationError',
    'APIError',
]
