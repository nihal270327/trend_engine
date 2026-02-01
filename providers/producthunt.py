"""
Product Hunt Trends Provider - Trending products and launches.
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


class ProductHuntTrends(BaseProvider):
    """Fetch trending data from Product Hunt."""

    PRODUCTHUNT_API = "https://api.producthunt.com/v2/api/graphql"

    def __init__(self, demo_mode: bool = False, token: str = ""):
        super().__init__(demo_mode)
        self.token = token

    def _get_headers(self) -> dict[str, str]:
        """Get headers for Product Hunt API requests."""
        headers = {
            'Accept': 'application/json',
            'Content-Type': 'application/json',
            'User-Agent': 'TrendEngine/4.0'
        }
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'
        return headers

    def get_trending_products(self, limit: int = 20) -> pd.DataFrame:
        """Fetch today's trending products from Product Hunt."""
        logger.info("Fetching Product Hunt trending products...")

        cache_key = 'producthunt_trending'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        if self.demo_mode or not self.token:
            return self._generate_demo_products()

        try:
            query = """
            query {
                posts(first: %d, order: RANKING) {
                    edges {
                        node {
                            id
                            name
                            tagline
                            description
                            url
                            votesCount
                            commentsCount
                            createdAt
                            website
                            topics {
                                edges {
                                    node {
                                        name
                                    }
                                }
                            }
                            makers {
                                name
                                username
                            }
                            thumbnail {
                                url
                            }
                        }
                    }
                }
            }
            """ % limit

            response = requests.post(
                self.PRODUCTHUNT_API,
                json={'query': query},
                headers=self._get_headers(),
                timeout=15
            )
            response.raise_for_status()
            data = response.json()

            products = []
            for edge in data.get('data', {}).get('posts', {}).get('edges', []):
                node = edge.get('node', {})
                topics = [t['node']['name'] for t in node.get('topics', {}).get('edges', [])]
                makers = [m['name'] for m in node.get('makers', [])]

                products.append({
                    'id': node.get('id', ''),
                    'name': node.get('name', ''),
                    'tagline': node.get('tagline', ''),
                    'description': (node.get('description', '') or '')[:300],
                    'url': node.get('url', ''),
                    'website': node.get('website', ''),
                    'votes': node.get('votesCount', 0),
                    'comments': node.get('commentsCount', 0),
                    'created_at': node.get('createdAt', '')[:10],
                    'topics': topics[:3],
                    'makers': makers[:2],
                    'thumbnail': (node.get('thumbnail') or {}).get('url', ''),
                })

            df = pd.DataFrame(products)
            self._set_cached(cache_key, df)
            return df

        except Exception as e:
            logger.error(f"Error fetching Product Hunt trending: {e}")
            return self._generate_demo_products()

    def get_products_by_topic(self, topic: str, limit: int = 20) -> pd.DataFrame:
        """Fetch products by topic/category."""
        logger.info(f"Fetching Product Hunt products for topic: {topic}")

        cache_key = f'producthunt_topic_{topic}'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        if self.demo_mode or not self.token:
            return self._generate_demo_products_by_topic(topic)

        try:
            query = """
            query {
                topic(slug: "%s") {
                    posts(first: %d) {
                        edges {
                            node {
                                id
                                name
                                tagline
                                url
                                votesCount
                                commentsCount
                                createdAt
                            }
                        }
                    }
                }
            }
            """ % (topic, limit)

            response = requests.post(
                self.PRODUCTHUNT_API,
                json={'query': query},
                headers=self._get_headers(),
                timeout=15
            )
            response.raise_for_status()
            data = response.json()

            products = []
            topic_data = data.get('data', {}).get('topic', {})
            if topic_data:
                for edge in topic_data.get('posts', {}).get('edges', []):
                    node = edge.get('node', {})
                    products.append({
                        'id': node.get('id', ''),
                        'name': node.get('name', ''),
                        'tagline': node.get('tagline', ''),
                        'url': node.get('url', ''),
                        'votes': node.get('votesCount', 0),
                        'comments': node.get('commentsCount', 0),
                        'created_at': node.get('createdAt', '')[:10],
                        'topic': topic,
                    })

            df = pd.DataFrame(products)
            self._set_cached(cache_key, df)
            return df

        except Exception as e:
            logger.error(f"Error fetching products by topic: {e}")
            return self._generate_demo_products_by_topic(topic)

    def get_daily_top(self, date: str | None = None, limit: int = 10) -> pd.DataFrame:
        """Get top products for a specific date."""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')

        logger.info(f"Fetching Product Hunt top for {date}...")

        cache_key = f'producthunt_daily_{date}'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        if self.demo_mode or not self.token:
            return self._generate_demo_products()

        # Use trending as fallback since daily requires specific API access
        return self.get_trending_products(limit)

    def get_upcoming_products(self, limit: int = 10) -> pd.DataFrame:
        """Get upcoming product launches."""
        logger.info("Fetching Product Hunt upcoming products...")

        if self.demo_mode or not self.token:
            return self._generate_demo_upcoming()

        # Upcoming products endpoint may have different access
        # Return demo data for now
        return self._generate_demo_upcoming()

    def _generate_demo_products(self) -> pd.DataFrame:
        demo_products = [
            {'name': 'AI Code Assistant Pro', 'tagline': 'Your intelligent coding companion', 'votes': 1234, 'topic': 'Developer Tools'},
            {'name': 'DesignFlow', 'tagline': 'Collaborative design for remote teams', 'votes': 987, 'topic': 'Design'},
            {'name': 'DataSync Cloud', 'tagline': 'Real-time data synchronization made easy', 'votes': 876, 'topic': 'Productivity'},
            {'name': 'MeetingBot', 'tagline': 'AI-powered meeting notes and action items', 'votes': 765, 'topic': 'Productivity'},
            {'name': 'CryptoTracker Pro', 'tagline': 'Track your crypto portfolio in real-time', 'votes': 654, 'topic': 'Fintech'},
            {'name': 'HealthMetrics', 'tagline': 'Personal health analytics dashboard', 'votes': 543, 'topic': 'Health'},
            {'name': 'AutoDeploy', 'tagline': 'One-click deployment for any stack', 'votes': 432, 'topic': 'Developer Tools'},
            {'name': 'ContentAI', 'tagline': 'Generate engaging content with AI', 'votes': 321, 'topic': 'Marketing'},
        ]

        data = []
        for i, product in enumerate(demo_products):
            data.append({
                'id': f'demo_{i}',
                'name': product['name'],
                'tagline': product['tagline'],
                'description': f"Demo description for {product['name']}. A great product for {product['topic'].lower()}.",
                'url': f'https://producthunt.com/posts/{product["name"].lower().replace(" ", "-")}',
                'website': f'https://{product["name"].lower().replace(" ", "")}.com',
                'votes': product['votes'],
                'comments': int(product['votes'] * random.uniform(0.05, 0.15)),
                'created_at': (datetime.now() - timedelta(hours=i*2)).strftime('%Y-%m-%d'),
                'topics': [product['topic'], 'Tech', 'Startup'],
                'makers': [f'Maker {i+1}'],
                'thumbnail': '',
            })
        return pd.DataFrame(data)

    def _generate_demo_products_by_topic(self, topic: str) -> pd.DataFrame:
        demo_products = [
            {'name': f'{topic.title()} Tool 1', 'tagline': f'Best {topic} solution', 'votes': 500},
            {'name': f'{topic.title()} Pro', 'tagline': f'Professional {topic} platform', 'votes': 400},
            {'name': f'{topic.title()} Hub', 'tagline': f'All-in-one {topic} suite', 'votes': 300},
        ]

        data = []
        for i, product in enumerate(demo_products):
            data.append({
                'id': f'topic_{i}',
                'name': product['name'],
                'tagline': product['tagline'],
                'url': f'https://producthunt.com/posts/{product["name"].lower().replace(" ", "-")}',
                'votes': product['votes'],
                'comments': int(product['votes'] * 0.1),
                'created_at': (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d'),
                'topic': topic,
            })
        return pd.DataFrame(data)

    def _generate_demo_upcoming(self) -> pd.DataFrame:
        upcoming = [
            {'name': 'NextGen Platform', 'tagline': 'The future of collaboration'},
            {'name': 'AI Writer 2.0', 'tagline': 'Write better, faster with AI'},
            {'name': 'CloudSync Pro', 'tagline': 'Enterprise cloud management'},
        ]

        data = []
        for i, product in enumerate(upcoming):
            data.append({
                'id': f'upcoming_{i}',
                'name': product['name'],
                'tagline': product['tagline'],
                'launch_date': (datetime.now() + timedelta(days=i+1)).strftime('%Y-%m-%d'),
                'subscribers': random.randint(100, 1000),
            })
        return pd.DataFrame(data)
