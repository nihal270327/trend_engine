"""
Instagram Trends Provider - Trending hashtags, reels, and creators.
"""

from __future__ import annotations

import logging
import random
from datetime import datetime, timedelta
from typing import Any

import pandas as pd

from .base import BaseProvider

logger = logging.getLogger(__name__)


class InstagramTrends(BaseProvider):
    """Fetch trending data from Instagram.

    Note: Instagram's official API has strict access requirements.
    This provider uses curated trend data and simulated metrics.
    """

    CATEGORIES = [
        'fashion', 'beauty', 'fitness', 'food', 'travel',
        'lifestyle', 'photography', 'art', 'music', 'comedy',
        'pets', 'tech', 'business', 'education', 'sports'
    ]

    def __init__(self, demo_mode: bool = False):
        super().__init__(demo_mode)
        self._use_demo = True

    def get_trending_hashtags(self, limit: int = 20) -> pd.DataFrame:
        """Get trending hashtags on Instagram."""
        logger.info("Fetching Instagram trending hashtags...")

        cache_key = 'instagram_hashtags'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        df = self._generate_trending_hashtags(limit)
        self._set_cached(cache_key, df)
        return df

    def get_trending_reels(self, limit: int = 20) -> pd.DataFrame:
        """Get trending reels on Instagram."""
        logger.info("Fetching Instagram trending reels...")

        cache_key = 'instagram_reels'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        df = self._generate_trending_reels(limit)
        self._set_cached(cache_key, df)
        return df

    def get_trending_creators(self, limit: int = 20) -> pd.DataFrame:
        """Get trending creators on Instagram."""
        logger.info("Fetching Instagram trending creators...")

        cache_key = 'instagram_creators'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        df = self._generate_trending_creators(limit)
        self._set_cached(cache_key, df)
        return df

    def get_trending_audio(self, limit: int = 15) -> pd.DataFrame:
        """Get trending audio/music on Instagram Reels."""
        logger.info("Fetching Instagram trending audio...")

        cache_key = 'instagram_audio'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        df = self._generate_trending_audio(limit)
        self._set_cached(cache_key, df)
        return df

    def get_engagement_metrics(self) -> pd.DataFrame:
        """Get platform-wide engagement metrics."""
        logger.info("Fetching Instagram engagement metrics...")

        cache_key = 'instagram_metrics'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        df = self._generate_engagement_metrics()
        self._set_cached(cache_key, df)
        return df

    def get_time_series_data(self, metric: str = 'engagement', days: int = 30) -> pd.DataFrame:
        """Get historical time series data for charts."""
        logger.info(f"Generating Instagram time series for {metric}...")

        cache_key = f'instagram_timeseries_{metric}_{days}'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        df = self._generate_time_series(metric, days)
        self._set_cached(cache_key, df)
        return df

    def get_all_trends(self) -> dict[str, pd.DataFrame]:
        """Get all trending data from Instagram."""
        return {
            'hashtags': self.get_trending_hashtags(),
            'reels': self.get_trending_reels(),
            'creators': self.get_trending_creators(),
            'audio': self.get_trending_audio(),
        }

    def _generate_trending_hashtags(self, limit: int) -> pd.DataFrame:
        """Generate trending hashtags data."""
        hashtags = [
            {'tag': 'instagood', 'posts': '2.1B', 'category': 'general', 'growth': 2.3},
            {'tag': 'love', 'posts': '2.0B', 'category': 'lifestyle', 'growth': 1.8},
            {'tag': 'fashion', 'posts': '1.1B', 'category': 'fashion', 'growth': 3.5},
            {'tag': 'photooftheday', 'posts': '980M', 'category': 'photography', 'growth': 2.1},
            {'tag': 'photography', 'posts': '920M', 'category': 'photography', 'growth': 2.8},
            {'tag': 'art', 'posts': '850M', 'category': 'art', 'growth': 4.2},
            {'tag': 'beautiful', 'posts': '780M', 'category': 'lifestyle', 'growth': 1.5},
            {'tag': 'nature', 'posts': '720M', 'category': 'nature', 'growth': 3.1},
            {'tag': 'travel', 'posts': '680M', 'category': 'travel', 'growth': 5.2},
            {'tag': 'fitness', 'posts': '520M', 'category': 'fitness', 'growth': 4.8},
            {'tag': 'food', 'posts': '480M', 'category': 'food', 'growth': 3.9},
            {'tag': 'style', 'posts': '450M', 'category': 'fashion', 'growth': 2.7},
            {'tag': 'beauty', 'posts': '420M', 'category': 'beauty', 'growth': 4.1},
            {'tag': 'music', 'posts': '380M', 'category': 'music', 'growth': 3.3},
            {'tag': 'motivation', 'posts': '350M', 'category': 'lifestyle', 'growth': 2.9},
            {'tag': 'gym', 'posts': '320M', 'category': 'fitness', 'growth': 3.6},
            {'tag': 'sunset', 'posts': '290M', 'category': 'nature', 'growth': 2.4},
            {'tag': 'makeup', 'posts': '260M', 'category': 'beauty', 'growth': 4.5},
            {'tag': 'coffee', 'posts': '240M', 'category': 'food', 'growth': 3.2},
            {'tag': 'weekend', 'posts': '220M', 'category': 'lifestyle', 'growth': 1.9},
        ]

        data = []
        for i, h in enumerate(hashtags[:limit]):
            data.append({
                'rank': i + 1,
                'hashtag': f"#{h['tag']}",
                'posts': h['posts'],
                'category': h['category'],
                'growth_pct': h['growth'] + random.uniform(-0.5, 0.5),
                'daily_posts': f"{random.randint(50, 500)}K",
                'avg_likes': f"{random.randint(500, 5000)}",
            })
        return pd.DataFrame(data)

    def _generate_trending_reels(self, limit: int) -> pd.DataFrame:
        """Generate trending reels data."""
        reels = [
            {'title': 'Dance Challenge 2025', 'creator': 'dancequeen', 'views': 45.2, 'category': 'dance'},
            {'title': 'GRWM Morning Routine', 'creator': 'beautyguru', 'views': 38.5, 'category': 'beauty'},
            {'title': 'Workout Motivation', 'creator': 'fitlife', 'views': 32.1, 'category': 'fitness'},
            {'title': 'Cooking Hack You Need', 'creator': 'chefmode', 'views': 28.7, 'category': 'food'},
            {'title': 'Travel Vlog: Bali', 'creator': 'wanderlust', 'views': 25.3, 'category': 'travel'},
            {'title': 'Fashion Haul', 'creator': 'styleboss', 'views': 22.8, 'category': 'fashion'},
            {'title': 'Comedy Skit', 'creator': 'funnyman', 'views': 20.1, 'category': 'comedy'},
            {'title': 'Pet Compilation', 'creator': 'petlover', 'views': 18.5, 'category': 'pets'},
            {'title': 'Tech Review', 'creator': 'gadgetguy', 'views': 15.2, 'category': 'tech'},
            {'title': 'Art Process', 'creator': 'artistlife', 'views': 12.8, 'category': 'art'},
        ]

        data = []
        for i, r in enumerate(reels[:limit]):
            data.append({
                'rank': i + 1,
                'title': r['title'],
                'creator': f"@{r['creator']}",
                'views': f"{r['views']}M",
                'views_num': r['views'] * 1_000_000,
                'likes': f"{random.randint(1, 10)}M",
                'comments': f"{random.randint(10, 200)}K",
                'shares': f"{random.randint(5, 100)}K",
                'category': r['category'],
                'duration': f"{random.randint(15, 90)}s",
                'posted': (datetime.now() - timedelta(hours=random.randint(1, 72))).strftime('%Y-%m-%d %H:%M'),
            })
        return pd.DataFrame(data)

    def _generate_trending_creators(self, limit: int) -> pd.DataFrame:
        """Generate trending creators data."""
        creators = [
            {'username': 'fashionista', 'name': 'Fashion Queen', 'followers': 28.5, 'category': 'Fashion'},
            {'username': 'fitnessguru', 'name': 'Fitness Master', 'followers': 22.3, 'category': 'Fitness'},
            {'username': 'foodlover', 'name': 'Chef At Home', 'followers': 18.7, 'category': 'Food'},
            {'username': 'travelmore', 'name': 'World Explorer', 'followers': 15.2, 'category': 'Travel'},
            {'username': 'beautytips', 'name': 'Beauty Expert', 'followers': 12.8, 'category': 'Beauty'},
            {'username': 'comedyking', 'name': 'Laugh Daily', 'followers': 10.5, 'category': 'Comedy'},
            {'username': 'artworld', 'name': 'Digital Artist', 'followers': 8.9, 'category': 'Art'},
            {'username': 'musicvibes', 'name': 'Music Producer', 'followers': 7.2, 'category': 'Music'},
            {'username': 'petparent', 'name': 'Pet Life', 'followers': 5.8, 'category': 'Pets'},
            {'username': 'techreview', 'name': 'Tech Insider', 'followers': 4.5, 'category': 'Tech'},
        ]

        data = []
        for i, c in enumerate(creators[:limit]):
            engagement = random.uniform(2.5, 8.5)
            data.append({
                'rank': i + 1,
                'username': f"@{c['username']}",
                'name': c['name'],
                'followers': f"{c['followers']}M",
                'followers_num': c['followers'] * 1_000_000,
                'following': f"{random.randint(100, 2000)}",
                'posts': f"{random.randint(500, 5000)}",
                'avg_likes': f"{random.randint(100, 800)}K",
                'engagement_rate': f"{engagement:.1f}%",
                'engagement_num': engagement,
                'category': c['category'],
                'verified': random.choice([True, True, True, False]),
                'growth_30d': f"+{random.uniform(1, 15):.1f}%",
            })
        return pd.DataFrame(data)

    def _generate_trending_audio(self, limit: int) -> pd.DataFrame:
        """Generate trending audio data."""
        audio = [
            {'name': 'Viral Sound 2025', 'artist': 'Trending Artist', 'reels': 2.5},
            {'name': 'Dance Beat Drop', 'artist': 'DJ Popular', 'reels': 2.1},
            {'name': 'Aesthetic Vibes', 'artist': 'Lo-Fi Producer', 'reels': 1.8},
            {'name': 'Comedy Remix', 'artist': 'Meme Sound', 'reels': 1.5},
            {'name': 'Motivation Speech', 'artist': 'Speaker Name', 'reels': 1.2},
            {'name': 'Workout Pump', 'artist': 'Gym Music', 'reels': 1.0},
            {'name': 'Cooking Theme', 'artist': 'Kitchen Beats', 'reels': 0.8},
            {'name': 'Travel Montage', 'artist': 'Adventure Sounds', 'reels': 0.7},
            {'name': 'GRWM Tune', 'artist': 'Beauty Beats', 'reels': 0.6},
            {'name': 'Pet Video Music', 'artist': 'Cute Sounds', 'reels': 0.5},
        ]

        data = []
        for i, a in enumerate(audio[:limit]):
            data.append({
                'rank': i + 1,
                'name': a['name'],
                'artist': a['artist'],
                'reels_count': f"{a['reels']}M",
                'reels_num': a['reels'] * 1_000_000,
                'duration': f"{random.randint(15, 60)}s",
                'saves': f"{random.randint(50, 500)}K",
                'trending_days': random.randint(1, 14),
                'genre': random.choice(['Pop', 'Hip-Hop', 'EDM', 'Lo-Fi', 'Acoustic', 'Remix']),
            })
        return pd.DataFrame(data)

    def _generate_engagement_metrics(self) -> pd.DataFrame:
        """Generate platform engagement metrics."""
        metrics = [
            {'metric': 'Daily Active Users', 'value': '500M', 'change': '+2.3%'},
            {'metric': 'Reels Watched/Day', 'value': '200B', 'change': '+15.2%'},
            {'metric': 'Stories Shared/Day', 'value': '1B', 'change': '+5.1%'},
            {'metric': 'Avg. Session Time', 'value': '30min', 'change': '+8.7%'},
            {'metric': 'Posts/Day', 'value': '100M', 'change': '+3.2%'},
            {'metric': 'Engagement Rate', 'value': '4.7%', 'change': '+0.3%'},
        ]
        return pd.DataFrame(metrics)

    def _generate_time_series(self, metric: str, days: int) -> pd.DataFrame:
        """Generate time series data for charts."""
        base_values = {
            'engagement': 4.5,
            'followers_growth': 2.0,
            'reels_views': 150,
            'hashtag_usage': 50,
            'story_views': 80,
        }

        base = base_values.get(metric, 50)
        dates = []
        values = []

        for i in range(days):
            date = datetime.now() - timedelta(days=days - i - 1)
            dates.append(date.strftime('%Y-%m-%d'))

            # Add trend and noise
            trend = i * 0.02
            noise = random.uniform(-base * 0.1, base * 0.1)
            seasonal = 0.5 * (1 if date.weekday() >= 5 else 0)  # Weekend boost
            values.append(round(base + trend + noise + seasonal, 2))

        return pd.DataFrame({
            'date': dates,
            'value': values,
            'metric': metric
        })
