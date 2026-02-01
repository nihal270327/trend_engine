"""
Reddit Trends Provider - Trending subreddits and posts.
"""

from __future__ import annotations

import logging
import random
from datetime import datetime, timedelta
from typing import Any

import pandas as pd
import requests

from .base import BaseProvider

logger = logging.getLogger(__name__)


class RedditTrends(BaseProvider):
    """Fetch trending data from Reddit."""

    REDDIT_BASE = "https://www.reddit.com"

    POPULAR_SUBREDDITS = [
        'technology', 'programming', 'datascience', 'machinelearning',
        'artificial', 'python', 'javascript', 'webdev', 'startups',
        'entrepreneur', 'stocks', 'cryptocurrency', 'wallstreetbets',
        'news', 'worldnews', 'science', 'futurology'
    ]

    def __init__(self, demo_mode: bool = False, client_id: str = "",
                 client_secret: str = "", user_agent: str = "TrendEngine/4.0"):
        super().__init__(demo_mode)
        self.client_id = client_id
        self.client_secret = client_secret
        self.user_agent = user_agent
        self._access_token: str | None = None

    def _get_headers(self) -> dict[str, str]:
        """Get headers for Reddit API requests."""
        return {'User-Agent': self.user_agent}

    def get_trending_posts(self, subreddit: str = 'all',
                          sort: str = 'hot', limit: int = 25) -> pd.DataFrame:
        """Fetch trending posts from a subreddit."""
        logger.info(f"Fetching Reddit posts from r/{subreddit}...")

        cache_key = f'reddit_{subreddit}_{sort}'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        if self.demo_mode:
            return self._generate_demo_posts(subreddit)

        try:
            url = f"{self.REDDIT_BASE}/r/{subreddit}/{sort}.json"
            params = {'limit': limit, 'raw_json': 1}
            response = requests.get(url, params=params,
                                   headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            data = response.json()

            posts = []
            for child in data.get('data', {}).get('children', []):
                post = child.get('data', {})
                posts.append({
                    'title': post.get('title', ''),
                    'subreddit': post.get('subreddit', ''),
                    'score': post.get('score', 0),
                    'upvote_ratio': post.get('upvote_ratio', 0),
                    'num_comments': post.get('num_comments', 0),
                    'author': post.get('author', ''),
                    'url': f"https://reddit.com{post.get('permalink', '')}",
                    'created_utc': datetime.fromtimestamp(
                        post.get('created_utc', 0)
                    ).strftime('%Y-%m-%d %H:%M'),
                    'is_self': post.get('is_self', False),
                    'domain': post.get('domain', ''),
                    'flair': post.get('link_flair_text', '')
                })

            df = pd.DataFrame(posts)
            self._set_cached(cache_key, df)
            return df

        except Exception as e:
            logger.error(f"Error fetching Reddit posts: {e}")
            return self._generate_demo_posts(subreddit)

    def get_rising_posts(self, subreddit: str = 'all', limit: int = 25) -> pd.DataFrame:
        """Fetch rising posts - potential viral content."""
        return self.get_trending_posts(subreddit, sort='rising', limit=limit)

    def get_top_posts(self, subreddit: str = 'all',
                     time_filter: str = 'day', limit: int = 25) -> pd.DataFrame:
        """Fetch top posts for a time period."""
        logger.info(f"Fetching top posts from r/{subreddit} ({time_filter})...")

        cache_key = f'reddit_top_{subreddit}_{time_filter}'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        if self.demo_mode:
            return self._generate_demo_posts(subreddit)

        try:
            url = f"{self.REDDIT_BASE}/r/{subreddit}/top.json"
            params = {'limit': limit, 't': time_filter, 'raw_json': 1}
            response = requests.get(url, params=params,
                                   headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            data = response.json()

            posts = []
            for child in data.get('data', {}).get('children', []):
                post = child.get('data', {})
                posts.append({
                    'title': post.get('title', ''),
                    'subreddit': post.get('subreddit', ''),
                    'score': post.get('score', 0),
                    'upvote_ratio': post.get('upvote_ratio', 0),
                    'num_comments': post.get('num_comments', 0),
                    'author': post.get('author', ''),
                    'url': f"https://reddit.com{post.get('permalink', '')}",
                    'created_utc': datetime.fromtimestamp(
                        post.get('created_utc', 0)
                    ).strftime('%Y-%m-%d %H:%M'),
                })

            df = pd.DataFrame(posts)
            self._set_cached(cache_key, df)
            return df

        except Exception as e:
            logger.error(f"Error fetching top posts: {e}")
            return self._generate_demo_posts(subreddit)

    def get_subreddit_info(self, subreddit: str) -> dict[str, Any]:
        """Get information about a subreddit."""
        logger.info(f"Fetching info for r/{subreddit}...")

        if self.demo_mode:
            return self._generate_demo_subreddit_info(subreddit)

        try:
            url = f"{self.REDDIT_BASE}/r/{subreddit}/about.json"
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            data = response.json().get('data', {})

            return {
                'name': data.get('display_name', ''),
                'title': data.get('title', ''),
                'description': data.get('public_description', ''),
                'subscribers': data.get('subscribers', 0),
                'active_users': data.get('accounts_active', 0),
                'created_utc': datetime.fromtimestamp(
                    data.get('created_utc', 0)
                ).strftime('%Y-%m-%d'),
                'over18': data.get('over18', False),
            }

        except Exception as e:
            logger.error(f"Error fetching subreddit info: {e}")
            return self._generate_demo_subreddit_info(subreddit)

    def get_multi_subreddit_trends(self, subreddits: list[str] | None = None,
                                   limit_per_sub: int = 5) -> pd.DataFrame:
        """Fetch trending posts from multiple subreddits."""
        if subreddits is None:
            subreddits = self.POPULAR_SUBREDDITS[:8]

        all_posts = []
        for sub in subreddits:
            df = self.get_trending_posts(sub, limit=limit_per_sub)
            all_posts.append(df)

        if all_posts:
            combined = pd.concat(all_posts, ignore_index=True)
            return combined.sort_values('score', ascending=False)
        return pd.DataFrame()

    def _generate_demo_posts(self, subreddit: str) -> pd.DataFrame:
        demo_posts = [
            {'title': 'Breaking: Major tech company announces new AI model',
             'score': 15234, 'num_comments': 1456},
            {'title': 'Discussion: The future of remote work in 2025',
             'score': 8765, 'num_comments': 892},
            {'title': 'I built a tool that tracks trending topics - feedback welcome',
             'score': 5432, 'num_comments': 234},
            {'title': 'Interesting study on productivity and open source',
             'score': 3210, 'num_comments': 178},
            {'title': 'AMA: Senior engineer at major tech company',
             'score': 2345, 'num_comments': 567},
        ]

        data = []
        for i, post in enumerate(demo_posts):
            data.append({
                'title': post['title'],
                'subreddit': subreddit if subreddit != 'all' else ['technology', 'programming', 'news'][i % 3],
                'score': post['score'],
                'upvote_ratio': round(random.uniform(0.85, 0.98), 2),
                'num_comments': post['num_comments'],
                'author': f'user_{random.randint(1000, 9999)}',
                'url': f'https://reddit.com/r/{subreddit}/comments/{i}',
                'created_utc': (datetime.now() - timedelta(hours=i*2)).strftime('%Y-%m-%d %H:%M'),
                'is_self': random.choice([True, False]),
                'domain': 'self.reddit' if random.random() > 0.5 else 'example.com',
                'flair': random.choice(['Discussion', 'News', 'Project', None])
            })
        return pd.DataFrame(data)

    def _generate_demo_subreddit_info(self, subreddit: str) -> dict[str, Any]:
        return {
            'name': subreddit,
            'title': f'The {subreddit.title()} Community',
            'description': f'A community for discussing {subreddit}',
            'subscribers': random.randint(100000, 5000000),
            'active_users': random.randint(1000, 50000),
            'created_utc': '2010-01-15',
            'over18': False,
        }
