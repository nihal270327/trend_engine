"""
Demo Data Provider - Provides sample data for testing and demos.
"""

from __future__ import annotations

import logging
import random
from datetime import datetime, timedelta
from typing import Any

import pandas as pd

from .base import BaseProvider

logger = logging.getLogger(__name__)


class DemoDataProvider(BaseProvider):
    """Provides demo/sample data for all trend categories."""

    def __init__(self):
        super().__init__(demo_mode=True)

    def get_all_demo_data(self) -> dict[str, Any]:
        """Get all demo data in one call."""
        return {
            'market': self.get_demo_market_data(),
            'news': self.get_demo_news_data(),
            'social': self.get_demo_social_data(),
            'tech': self.get_demo_tech_data(),
        }

    def get_demo_market_data(self) -> dict[str, pd.DataFrame]:
        """Get demo market data."""
        indices = pd.DataFrame([
            {'name': 'S&P 500', 'symbol': '^GSPC', 'price': 5234.18, 'change_pct': 0.82},
            {'name': 'Dow Jones', 'symbol': '^DJI', 'price': 39872.99, 'change_pct': 0.56},
            {'name': 'NASDAQ', 'symbol': '^IXIC', 'price': 16832.62, 'change_pct': 1.24},
            {'name': 'Russell 2000', 'symbol': '^RUT', 'price': 2124.55, 'change_pct': -0.32},
        ])

        crypto = pd.DataFrame([
            {'name': 'Bitcoin', 'symbol': 'BTC', 'price': 67234.56, 'change_24h': 2.34},
            {'name': 'Ethereum', 'symbol': 'ETH', 'price': 3456.78, 'change_24h': 1.89},
            {'name': 'Solana', 'symbol': 'SOL', 'price': 145.67, 'change_24h': 4.56},
            {'name': 'Cardano', 'symbol': 'ADA', 'price': 0.58, 'change_24h': -1.23},
        ])

        stocks = pd.DataFrame([
            {'symbol': 'NVDA', 'name': 'NVIDIA', 'price': 875.32, 'change_pct': 5.23},
            {'symbol': 'AAPL', 'name': 'Apple', 'price': 182.45, 'change_pct': 1.12},
            {'symbol': 'MSFT', 'name': 'Microsoft', 'price': 415.67, 'change_pct': 0.89},
            {'symbol': 'GOOGL', 'name': 'Alphabet', 'price': 156.78, 'change_pct': 2.34},
        ])

        return {'indices': indices, 'crypto': crypto, 'stocks': stocks}

    def get_demo_news_data(self) -> dict[str, pd.DataFrame]:
        """Get demo news data."""
        headlines = pd.DataFrame([
            {'title': 'Tech Giants Report Record Quarterly Earnings', 'source': 'Bloomberg', 'category': 'business'},
            {'title': 'New AI Model Achieves Human-Level Performance', 'source': 'TechCrunch', 'category': 'technology'},
            {'title': 'Global Climate Summit Reaches Historic Agreement', 'source': 'Reuters', 'category': 'world'},
            {'title': 'Federal Reserve Signals Policy Shift', 'source': 'WSJ', 'category': 'finance'},
            {'title': 'Breakthrough in Quantum Computing Announced', 'source': 'Nature', 'category': 'science'},
        ])

        hacker_news = pd.DataFrame([
            {'title': 'Show HN: Open-source AI assistant', 'score': 1234, 'comments': 456},
            {'title': 'Why Rust is taking over systems programming', 'score': 987, 'comments': 234},
            {'title': 'The hidden costs of microservices', 'score': 876, 'comments': 345},
            {'title': 'A deep dive into modern web performance', 'score': 765, 'comments': 123},
        ])

        return {'headlines': headlines, 'hacker_news': hacker_news}

    def get_demo_social_data(self) -> dict[str, pd.DataFrame]:
        """Get demo social media data."""
        reddit = pd.DataFrame([
            {'subreddit': 'technology', 'title': 'New smartphone features AI assistant', 'score': 15234},
            {'subreddit': 'programming', 'title': 'Best practices for code review', 'score': 8765},
            {'subreddit': 'datascience', 'title': 'ML model deployment strategies', 'score': 5432},
        ])

        youtube = pd.DataFrame([
            {'title': 'Tech Review: Latest Gadgets', 'channel': 'TechChannel', 'views': 5000000},
            {'title': 'Programming Tutorial Series', 'channel': 'CodeAcademy', 'views': 2500000},
            {'title': 'Science Explained Simply', 'channel': 'SciShow', 'views': 1800000},
        ])

        tiktok = pd.DataFrame([
            {'hashtag': '#tech', 'views': '50B+', 'category': 'technology'},
            {'hashtag': '#coding', 'views': '25B+', 'category': 'education'},
            {'hashtag': '#startup', 'views': '15B+', 'category': 'business'},
        ])

        return {'reddit': reddit, 'youtube': youtube, 'tiktok': tiktok}

    def get_demo_tech_data(self) -> dict[str, pd.DataFrame]:
        """Get demo tech/developer data."""
        github = pd.DataFrame([
            {'name': 'awesome-ai', 'stars': 45000, 'language': 'Python', 'description': 'AI resources'},
            {'name': 'next-framework', 'stars': 32000, 'language': 'TypeScript', 'description': 'Web framework'},
            {'name': 'rust-tools', 'stars': 18000, 'language': 'Rust', 'description': 'Dev tools'},
        ])

        producthunt = pd.DataFrame([
            {'name': 'AI Code Assistant', 'votes': 1234, 'tagline': 'Your coding companion'},
            {'name': 'DesignFlow', 'votes': 987, 'tagline': 'Collaborative design'},
            {'name': 'DataSync', 'votes': 765, 'tagline': 'Real-time sync'},
        ])

        return {'github': github, 'producthunt': producthunt}

    def generate_time_series(self, days: int = 30,
                            start_value: float = 100.0) -> pd.DataFrame:
        """Generate demo time series data."""
        dates = [(datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
                 for i in range(days, 0, -1)]

        values = [start_value]
        for _ in range(days - 1):
            change = random.uniform(-0.03, 0.035) * values[-1]
            values.append(values[-1] + change)

        return pd.DataFrame({
            'date': dates,
            'value': [round(v, 2) for v in values],
            'volume': [random.randint(1000000, 10000000) for _ in range(days)]
        })

    def generate_correlation_data(self, keywords: list[str],
                                  days: int = 30) -> pd.DataFrame:
        """Generate correlated trend data for multiple keywords."""
        dates = [(datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
                 for i in range(days, 0, -1)]

        data = {'date': dates}
        base_trend = [50 + random.uniform(-10, 10) for _ in range(days)]

        for keyword in keywords:
            noise = [random.uniform(-15, 15) for _ in range(days)]
            data[keyword] = [max(0, min(100, base_trend[i] + noise[i]))
                            for i in range(days)]

        return pd.DataFrame(data)
