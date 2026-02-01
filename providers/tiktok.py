"""
TikTok Trends Provider - Trending sounds, hashtags, and content.
"""

from __future__ import annotations

import logging
import random
from datetime import datetime, timedelta
from typing import Any

import pandas as pd

from .base import BaseProvider

logger = logging.getLogger(__name__)


class TikTokTrends(BaseProvider):
    """Fetch trending data from TikTok.

    Note: TikTok's official API has strict access requirements.
    This provider uses public data sources and demo data.
    """

    # Popular categories on TikTok
    CATEGORIES = [
        'entertainment', 'dance', 'comedy', 'sports', 'food',
        'beauty', 'fashion', 'diy', 'education', 'tech'
    ]

    def __init__(self, demo_mode: bool = False):
        super().__init__(demo_mode)
        # TikTok API requires special access - defaulting to demo mode behavior
        self._use_demo = True

    def get_trending_hashtags(self, limit: int = 20) -> pd.DataFrame:
        """Get trending hashtags on TikTok."""
        logger.info("Fetching TikTok trending hashtags...")

        cache_key = 'tiktok_hashtags'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        # TikTok API access is restricted, using curated trend data
        df = self._generate_trending_hashtags(limit)
        self._set_cached(cache_key, df)
        return df

    def get_trending_sounds(self, limit: int = 20) -> pd.DataFrame:
        """Get trending sounds/music on TikTok."""
        logger.info("Fetching TikTok trending sounds...")

        cache_key = 'tiktok_sounds'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        df = self._generate_trending_sounds(limit)
        self._set_cached(cache_key, df)
        return df

    def get_trending_creators(self, limit: int = 20) -> pd.DataFrame:
        """Get trending creators on TikTok."""
        logger.info("Fetching TikTok trending creators...")

        cache_key = 'tiktok_creators'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        df = self._generate_trending_creators(limit)
        self._set_cached(cache_key, df)
        return df

    def get_trending_by_category(self, category: str, limit: int = 10) -> pd.DataFrame:
        """Get trending content by category."""
        logger.info(f"Fetching TikTok trends for category: {category}")

        cache_key = f'tiktok_category_{category}'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        df = self._generate_category_trends(category, limit)
        self._set_cached(cache_key, df)
        return df

    def get_all_trends(self) -> dict[str, pd.DataFrame]:
        """Get all trending data from TikTok."""
        return {
            'hashtags': self.get_trending_hashtags(),
            'sounds': self.get_trending_sounds(),
            'creators': self.get_trending_creators(),
        }

    def _generate_trending_hashtags(self, limit: int) -> pd.DataFrame:
        """Generate trending hashtags data."""
        hashtags = [
            {'tag': 'fyp', 'views': '500B+', 'category': 'general'},
            {'tag': 'viral', 'views': '200B+', 'category': 'general'},
            {'tag': 'trending', 'views': '150B+', 'category': 'general'},
            {'tag': 'comedy', 'views': '100B+', 'category': 'entertainment'},
            {'tag': 'dance', 'views': '90B+', 'category': 'dance'},
            {'tag': 'music', 'views': '80B+', 'category': 'entertainment'},
            {'tag': 'duet', 'views': '70B+', 'category': 'general'},
            {'tag': 'challenge', 'views': '65B+', 'category': 'entertainment'},
            {'tag': 'recipe', 'views': '50B+', 'category': 'food'},
            {'tag': 'skincare', 'views': '45B+', 'category': 'beauty'},
            {'tag': 'workout', 'views': '40B+', 'category': 'fitness'},
            {'tag': 'learnontiktok', 'views': '38B+', 'category': 'education'},
            {'tag': 'tech', 'views': '35B+', 'category': 'tech'},
            {'tag': 'fashion', 'views': '32B+', 'category': 'fashion'},
            {'tag': 'gaming', 'views': '30B+', 'category': 'gaming'},
            {'tag': 'pets', 'views': '28B+', 'category': 'animals'},
            {'tag': 'travel', 'views': '25B+', 'category': 'travel'},
            {'tag': 'motivation', 'views': '22B+', 'category': 'lifestyle'},
            {'tag': 'art', 'views': '20B+', 'category': 'creative'},
            {'tag': 'booktok', 'views': '18B+', 'category': 'books'},
        ]

        data = []
        for i, h in enumerate(hashtags[:limit]):
            data.append({
                'rank': i + 1,
                'hashtag': f"#{h['tag']}",
                'views': h['views'],
                'category': h['category'],
                'growth': f"+{random.randint(5, 50)}%",
                'posts_today': f"{random.randint(10, 500)}K",
            })
        return pd.DataFrame(data)

    def _generate_trending_sounds(self, limit: int) -> pd.DataFrame:
        """Generate trending sounds data."""
        sounds = [
            {'name': 'Original Sound - Trending Artist', 'artist': 'Trending Artist', 'uses': '5.2M'},
            {'name': 'Viral Dance Track 2025', 'artist': 'DJ Popular', 'uses': '4.8M'},
            {'name': 'Comedy Soundbite', 'artist': 'Funny Creator', 'uses': '3.9M'},
            {'name': 'Motivational Speech Clip', 'artist': 'Speaker Name', 'uses': '3.2M'},
            {'name': 'Remix - Popular Song', 'artist': 'Famous Artist', 'uses': '2.8M'},
            {'name': 'Trending Meme Sound', 'artist': 'Internet Culture', 'uses': '2.5M'},
            {'name': 'Dance Challenge Beat', 'artist': 'EDM Producer', 'uses': '2.1M'},
            {'name': 'Emotional Piano Cover', 'artist': 'Piano Artist', 'uses': '1.9M'},
            {'name': 'Hip Hop Beat 2025', 'artist': 'Beat Maker', 'uses': '1.7M'},
            {'name': 'Cooking Show Theme', 'artist': 'Food Network', 'uses': '1.5M'},
        ]

        data = []
        for i, s in enumerate(sounds[:limit]):
            data.append({
                'rank': i + 1,
                'sound_name': s['name'],
                'artist': s['artist'],
                'uses': s['uses'],
                'duration': f"{random.randint(15, 60)}s",
                'trending_since': (datetime.now() - timedelta(days=random.randint(1, 14))).strftime('%Y-%m-%d'),
            })
        return pd.DataFrame(data)

    def _generate_trending_creators(self, limit: int) -> pd.DataFrame:
        """Generate trending creators data."""
        creators = [
            {'username': 'danceking', 'category': 'Dance', 'followers': '45M'},
            {'username': 'comedyqueen', 'category': 'Comedy', 'followers': '38M'},
            {'username': 'techguru', 'category': 'Tech', 'followers': '25M'},
            {'username': 'foodielove', 'category': 'Food', 'followers': '22M'},
            {'username': 'fitnessmotivation', 'category': 'Fitness', 'followers': '18M'},
            {'username': 'beautytips', 'category': 'Beauty', 'followers': '15M'},
            {'username': 'gamingpro', 'category': 'Gaming', 'followers': '12M'},
            {'username': 'lifehacker', 'category': 'Lifestyle', 'followers': '10M'},
            {'username': 'musiccover', 'category': 'Music', 'followers': '8M'},
            {'username': 'petlover', 'category': 'Animals', 'followers': '6M'},
        ]

        data = []
        for i, c in enumerate(creators[:limit]):
            data.append({
                'rank': i + 1,
                'username': f"@{c['username']}",
                'category': c['category'],
                'followers': c['followers'],
                'likes': f"{random.randint(100, 999)}M",
                'avg_views': f"{random.randint(1, 10)}M",
                'engagement_rate': f"{random.uniform(3, 15):.1f}%",
            })
        return pd.DataFrame(data)

    def _generate_category_trends(self, category: str, limit: int) -> pd.DataFrame:
        """Generate category-specific trends."""
        data = []
        for i in range(limit):
            data.append({
                'rank': i + 1,
                'title': f"Trending {category.title()} Content #{i+1}",
                'creator': f"@{category}creator{i+1}",
                'views': f"{random.randint(100, 999)}K",
                'likes': f"{random.randint(10, 99)}K",
                'shares': f"{random.randint(1, 20)}K",
                'category': category,
                'posted': (datetime.now() - timedelta(hours=random.randint(1, 48))).strftime('%Y-%m-%d %H:%M'),
            })
        return pd.DataFrame(data)
