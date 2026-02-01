"""
Trend Engine Data Providers.
"""

from .market import MarketTrends
from .news import NewsTrends
from .reddit import RedditTrends
from .youtube import YouTubeTrends
from .github import GitHubTrends
from .producthunt import ProductHuntTrends
from .tiktok import TikTokTrends
from .instagram import InstagramTrends
from .twitter import TwitterTrends
from .demo import DemoDataProvider

__all__ = [
    'MarketTrends',
    'NewsTrends',
    'RedditTrends',
    'YouTubeTrends',
    'GitHubTrends',
    'ProductHuntTrends',
    'TikTokTrends',
    'InstagramTrends',
    'TwitterTrends',
    'DemoDataProvider',
]
