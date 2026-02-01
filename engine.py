"""
Trend Engine - Main orchestrator for trend data aggregation.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

import pandas as pd

from .config import TrendConfig
from .providers import (
    MarketTrends,
    NewsTrends,
    RedditTrends,
    YouTubeTrends,
    GitHubTrends,
    ProductHuntTrends,
    TikTokTrends,
    InstagramTrends,
    TwitterTrends,
    DemoDataProvider,
)

logger = logging.getLogger(__name__)


@dataclass
class TrendReport:
    """Container for trend analysis results."""
    timestamp: str
    market: dict[str, pd.DataFrame] | None = None
    news: dict[str, pd.DataFrame] | None = None
    social: dict[str, pd.DataFrame] | None = None
    tech: dict[str, pd.DataFrame] | None = None
    metadata: dict[str, Any] | None = None


class TrendEngine:
    """Main trend engine that aggregates data from multiple providers."""

    def __init__(self, config: TrendConfig | None = None):
        """Initialize the trend engine with optional configuration."""
        self.config = config or TrendConfig()
        self._init_providers()
        logger.info("TrendEngine initialized")

    def _init_providers(self) -> None:
        """Initialize all data providers."""
        demo = self.config.demo_mode

        self.market = MarketTrends(demo_mode=demo)
        self.news = NewsTrends(
            demo_mode=demo,
            newsapi_key=self.config.newsapi_key
        )
        self.reddit = RedditTrends(
            demo_mode=demo,
            client_id=self.config.reddit_client_id,
            client_secret=self.config.reddit_client_secret,
            user_agent=self.config.reddit_user_agent
        )
        self.youtube = YouTubeTrends(
            demo_mode=demo,
            api_key=self.config.youtube_api_key
        )
        self.github = GitHubTrends(
            demo_mode=demo,
            token=self.config.github_token
        )
        self.producthunt = ProductHuntTrends(
            demo_mode=demo,
            token=self.config.producthunt_token
        )
        self.tiktok = TikTokTrends(demo_mode=demo)
        self.instagram = InstagramTrends(demo_mode=demo)
        self.twitter = TwitterTrends(demo_mode=demo)
        self.demo = DemoDataProvider()

    # ==================== Market Data ====================

    def get_market_overview(self) -> dict[str, pd.DataFrame]:
        """Get complete market overview."""
        logger.info("Fetching market overview...")
        return {
            'indices': self.market.get_market_indices(),
            'gainers_losers': self.market.get_top_gainers_losers(),
            'crypto': self.market.get_trending_crypto(),
            'crypto_trending': self.market.get_crypto_trending(),
        }

    def get_stock_indices(self) -> pd.DataFrame:
        """Get major stock market indices."""
        return self.market.get_market_indices()

    def get_crypto_trends(self) -> pd.DataFrame:
        """Get cryptocurrency trends."""
        return self.market.get_trending_crypto()

    # ==================== News Data ====================

    def get_news_overview(self) -> dict[str, pd.DataFrame]:
        """Get complete news overview."""
        logger.info("Fetching news overview...")
        return {
            'google_news': self.news.get_all_news_categories(),
            'hacker_news': self.news.get_hacker_news(),
        }

    def get_top_news(self, category: str = 'top', limit: int = 20) -> pd.DataFrame:
        """Get top news articles."""
        return self.news.get_google_news(category, limit)

    def get_tech_news(self) -> pd.DataFrame:
        """Get technology news from Hacker News."""
        return self.news.get_hacker_news()

    # ==================== Social Media Data ====================

    def get_social_overview(self) -> dict[str, Any]:
        """Get complete social media trends overview."""
        logger.info("Fetching social media overview...")
        return {
            'reddit': {
                'trending': self.reddit.get_trending_posts(),
                'rising': self.reddit.get_rising_posts(),
            },
            'youtube': {
                'trending': self.youtube.get_trending_videos(),
            },
            'tiktok': self.tiktok.get_all_trends(),
            'instagram': self.instagram.get_all_trends(),
            'twitter': self.twitter.get_all_trends(),
        }

    def get_reddit_trends(self, subreddit: str = 'all', limit: int = 25) -> pd.DataFrame:
        """Get trending Reddit posts."""
        return self.reddit.get_trending_posts(subreddit, limit=limit)

    def get_youtube_trends(self, region: str = 'US', category: str = 'all') -> pd.DataFrame:
        """Get trending YouTube videos."""
        return self.youtube.get_trending_videos(region, category)

    def get_tiktok_trends(self) -> dict[str, pd.DataFrame]:
        """Get TikTok trends."""
        return self.tiktok.get_all_trends()

    def get_instagram_trends(self) -> dict[str, pd.DataFrame]:
        """Get Instagram trends."""
        return self.instagram.get_all_trends()

    def get_instagram_time_series(self, metric: str = 'engagement', days: int = 30) -> pd.DataFrame:
        """Get Instagram time series data for charts."""
        return self.instagram.get_time_series_data(metric, days)

    def get_twitter_trends(self, location: str = 'worldwide') -> dict[str, pd.DataFrame]:
        """Get Twitter/X trends."""
        return self.twitter.get_all_trends()

    def get_twitter_topics(self, location: str = 'worldwide', limit: int = 20) -> pd.DataFrame:
        """Get Twitter trending topics."""
        return self.twitter.get_trending_topics(location, limit)

    # ==================== Tech/Developer Data ====================

    def get_tech_overview(self) -> dict[str, Any]:
        """Get complete tech/developer trends overview."""
        logger.info("Fetching tech overview...")
        return {
            'github': {
                'trending': self.github.get_trending_repos(),
                'by_language': self.github.get_trending_by_language(),
            },
            'producthunt': {
                'trending': self.producthunt.get_trending_products(),
            },
        }

    def get_github_trends(self, language: str = '', since: str = 'daily') -> pd.DataFrame:
        """Get trending GitHub repositories."""
        return self.github.get_trending_repos(language, since)

    def get_producthunt_trends(self) -> pd.DataFrame:
        """Get trending Product Hunt products."""
        return self.producthunt.get_trending_products()

    # ==================== Aggregated Reports ====================

    def get_full_report(self) -> TrendReport:
        """Generate a complete trend report across all categories."""
        from datetime import datetime

        logger.info("Generating full trend report...")

        return TrendReport(
            timestamp=datetime.now().isoformat(),
            market=self.get_market_overview(),
            news=self.get_news_overview(),
            social=self.get_social_overview(),
            tech=self.get_tech_overview(),
            metadata={
                'demo_mode': self.config.demo_mode,
                'providers': [
                    'market', 'news', 'reddit', 'youtube',
                    'github', 'producthunt', 'tiktok', 'instagram'
                ]
            }
        )

    def get_quick_summary(self) -> dict[str, Any]:
        """Get a quick summary of key trends."""
        logger.info("Generating quick summary...")

        summary = {
            'market': {},
            'news': [],
            'social': {},
            'tech': {},
        }

        # Market summary
        try:
            indices = self.market.get_market_indices()
            if not indices.empty:
                summary['market']['indices'] = indices.head(3).to_dict('records')

            crypto = self.market.get_trending_crypto()
            if not crypto.empty:
                summary['market']['crypto'] = crypto.head(3).to_dict('records')
        except Exception as e:
            logger.error(f"Error fetching market summary: {e}")

        # News summary
        try:
            news = self.news.get_google_news('top', limit=5)
            if not news.empty:
                summary['news'] = news.to_dict('records')
        except Exception as e:
            logger.error(f"Error fetching news summary: {e}")

        # Social summary
        try:
            reddit = self.reddit.get_trending_posts(limit=5)
            if not reddit.empty:
                summary['social']['reddit'] = reddit.to_dict('records')
        except Exception as e:
            logger.error(f"Error fetching social summary: {e}")

        # Tech summary
        try:
            github = self.github.get_trending_repos(limit=5)
            if not github.empty:
                summary['tech']['github'] = github.to_dict('records')
        except Exception as e:
            logger.error(f"Error fetching tech summary: {e}")

        return summary

    def search_trends(self, query: str) -> dict[str, Any]:
        """Search for trends across multiple platforms."""
        logger.info(f"Searching trends for: {query}")

        results = {
            'query': query,
            'results': {}
        }

        # Search YouTube
        try:
            yt_results = self.youtube.search_videos(query, limit=10)
            if not yt_results.empty:
                results['results']['youtube'] = yt_results.to_dict('records')
        except Exception as e:
            logger.debug(f"YouTube search error: {e}")

        # Search GitHub
        try:
            gh_results = self.github.search_repos(query, limit=10)
            if not gh_results.empty:
                results['results']['github'] = gh_results.to_dict('records')
        except Exception as e:
            logger.debug(f"GitHub search error: {e}")

        return results

    # ==================== Utility Methods ====================

    def clear_cache(self) -> None:
        """Clear all provider caches."""
        self.market._cache.clear()
        self.news._cache.clear()
        self.reddit._cache.clear()
        self.youtube._cache.clear()
        self.github._cache.clear()
        self.producthunt._cache.clear()
        self.tiktok._cache.clear()
        self.instagram._cache.clear()
        logger.info("All caches cleared")

    def get_provider_status(self) -> dict[str, bool]:
        """Check the status of all providers."""
        return {
            'market': True,
            'news': bool(self.config.newsapi_key) or True,  # Works without API key
            'reddit': bool(self.config.reddit_client_id) or True,  # Public API works
            'youtube': bool(self.config.youtube_api_key),
            'github': bool(self.config.github_token) or True,  # Public API works
            'producthunt': bool(self.config.producthunt_token),
            'tiktok': True,  # Demo mode only
            'instagram': True,  # Demo mode only
        }
