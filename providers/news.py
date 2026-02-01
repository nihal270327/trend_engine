"""
News Trends Provider - Google News and Hacker News.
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

try:
    import feedparser
    FEEDPARSER_AVAILABLE = True
except ImportError:
    FEEDPARSER_AVAILABLE = False


class NewsTrends(BaseProvider):
    """Fetch news trends from Google News RSS and Hacker News."""

    GOOGLE_NEWS_RSS = "https://news.google.com/rss"
    GOOGLE_NEWS_TOPICS = {
        'top': '/rss',
        'world': '/rss/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRGx1YlY4U0FtVnVHZ0pWVXlnQVAB',
        'business': '/rss/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRGx6TVdZU0FtVnVHZ0pWVXlnQVAB',
        'technology': '/rss/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRGRqTVhZU0FtVnVHZ0pWVXlnQVAB',
        'science': '/rss/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRFp0Y1RjU0FtVnVHZ0pWVXlnQVAB',
    }
    HACKERNEWS_API = "https://hacker-news.firebaseio.com/v0"

    def __init__(self, demo_mode: bool = False, newsapi_key: str = ""):
        super().__init__(demo_mode)
        self.newsapi_key = newsapi_key

    def get_google_news(self, category: str = 'top', limit: int = 20) -> pd.DataFrame:
        """Fetch news from Google News RSS."""
        logger.info(f"Fetching Google News ({category})...")

        cache_key = f'google_news_{category}'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        if self.demo_mode or not FEEDPARSER_AVAILABLE:
            return self._generate_demo_news(category)

        try:
            topic_path = self.GOOGLE_NEWS_TOPICS.get(category, '/rss')
            url = f"{self.GOOGLE_NEWS_RSS}{topic_path}"
            feed = feedparser.parse(url)

            articles = []
            for entry in feed.entries[:limit]:
                title = entry.get('title', '')
                source = ''
                if ' - ' in title:
                    parts = title.rsplit(' - ', 1)
                    title, source = parts[0], parts[1] if len(parts) > 1 else ''

                articles.append({
                    'title': title, 'source': source,
                    'link': entry.get('link', ''),
                    'published': entry.get('published', ''),
                    'category': category
                })

            df = pd.DataFrame(articles)
            self._set_cached(cache_key, df)
            return df

        except Exception as e:
            logger.error(f"Error fetching Google News: {e}")
            return self._generate_demo_news(category)

    def get_all_news_categories(self) -> dict[str, pd.DataFrame]:
        """Fetch news from all categories."""
        results = {}
        for category in ['top', 'business', 'technology', 'science']:
            results[category] = self.get_google_news(category, limit=10)
        return results

    def get_hacker_news(self, story_type: str = 'top', limit: int = 20) -> pd.DataFrame:
        """Fetch stories from Hacker News."""
        logger.info(f"Fetching Hacker News ({story_type})...")

        cache_key = f'hackernews_{story_type}'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        if self.demo_mode:
            return self._generate_demo_hackernews()

        try:
            url = f"{self.HACKERNEWS_API}/{story_type}stories.json"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            story_ids = response.json()[:limit]

            stories = []
            for story_id in story_ids:
                try:
                    item_url = f"{self.HACKERNEWS_API}/item/{story_id}.json"
                    item = requests.get(item_url, timeout=5).json()
                    if item and item.get('type') == 'story':
                        stories.append({
                            'title': item.get('title', ''),
                            'url': item.get('url', ''),
                            'score': item.get('score', 0),
                            'comments': item.get('descendants', 0),
                            'author': item.get('by', ''),
                            'time': datetime.fromtimestamp(item.get('time', 0)).strftime('%Y-%m-%d %H:%M')
                        })
                except Exception:
                    pass

            df = pd.DataFrame(stories)
            self._set_cached(cache_key, df)
            return df

        except Exception as e:
            logger.error(f"Error fetching Hacker News: {e}")
            return self._generate_demo_hackernews()

    def _generate_demo_news(self, category: str) -> pd.DataFrame:
        news_data = {
            'top': [
                {'title': 'Global Summit Addresses Climate Change', 'source': 'Reuters'},
                {'title': 'Tech Giants Report Record Earnings', 'source': 'Bloomberg'},
                {'title': 'New AI Breakthrough in Drug Discovery', 'source': 'Nature'},
            ],
            'technology': [
                {'title': 'New Smartphone Features AI Assistant', 'source': 'The Verge'},
                {'title': 'Quantum Computing Milestone Achieved', 'source': 'MIT Tech Review'},
            ],
        }
        articles = news_data.get(category, news_data['top'])
        data = []
        for i, article in enumerate(articles):
            data.append({
                'title': article['title'], 'source': article['source'],
                'link': f'https://news.example.com/{i}',
                'published': (datetime.now() - timedelta(hours=i*2)).strftime('%a, %d %b %Y %H:%M:%S GMT'),
                'category': category
            })
        return pd.DataFrame(data)

    def _generate_demo_hackernews(self) -> pd.DataFrame:
        stories = [
            {'title': 'Show HN: Open-source ChatGPT alternative', 'score': 1234, 'comments': 456},
            {'title': 'The future of programming is natural language', 'score': 987, 'comments': 234},
            {'title': 'Why Rust is the future of systems programming', 'score': 876, 'comments': 345},
        ]
        data = []
        for i, story in enumerate(stories):
            data.append({
                'title': story['title'], 'url': f'https://example.com/{i}',
                'score': story['score'], 'comments': story['comments'],
                'author': f'user{random.randint(100, 999)}',
                'time': (datetime.now() - timedelta(hours=i)).strftime('%Y-%m-%d %H:%M')
            })
        return pd.DataFrame(data)
