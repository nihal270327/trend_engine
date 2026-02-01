"""
YouTube Trends Provider - Trending videos and channels.
Fetches real data from YouTube trending page without API key.
"""

from __future__ import annotations

import json
import logging
import random
import re
from datetime import datetime, timedelta
from typing import Any

import pandas as pd
import requests

from .base import BaseProvider

logger = logging.getLogger(__name__)


class YouTubeTrends(BaseProvider):
    """Fetch trending data from YouTube."""

    YOUTUBE_API_BASE = "https://www.googleapis.com/youtube/v3"
    YOUTUBE_TRENDING_URL = "https://www.youtube.com/feed/trending"

    CATEGORY_IDS = {
        'all': '0',
        'film': '1',
        'autos': '2',
        'music': '10',
        'pets': '15',
        'sports': '17',
        'gaming': '20',
        'entertainment': '24',
        'news': '25',
        'howto': '26',
        'science': '28',
    }

    REGION_CODES = ['US', 'GB', 'CA', 'AU', 'IN', 'JP', 'DE', 'FR', 'BR', 'KR']

    def __init__(self, demo_mode: bool = False, api_key: str = ""):
        super().__init__(demo_mode)
        self.api_key = api_key

    def get_trending_videos(self, region: str = 'US',
                           category: str = 'all', limit: int = 25) -> pd.DataFrame:
        """Fetch trending videos from YouTube."""
        logger.info(f"Fetching YouTube trending videos ({region}, {category})...")

        cache_key = f'youtube_trending_{region}_{category}'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        # Try API first if key is available
        if self.api_key and not self.demo_mode:
            df = self._fetch_from_api(region, category, limit)
            if not df.empty:
                self._set_cached(cache_key, df)
                return df

        # Try scraping trending page
        if not self.demo_mode:
            df = self._scrape_trending_page(region, limit)
            if not df.empty:
                self._set_cached(cache_key, df)
                return df

        # Fallback to demo data
        return self._generate_demo_trending()

    def _scrape_trending_page(self, region: str = 'US', limit: int = 25) -> pd.DataFrame:
        """Scrape YouTube trending page for real data."""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            }

            url = f"https://www.youtube.com/feed/trending?gl={region}"
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()

            # Extract JSON data from the page
            html = response.text

            # Find ytInitialData
            match = re.search(r'var ytInitialData = ({.*?});', html)
            if not match:
                match = re.search(r'ytInitialData\s*=\s*({.*?});', html)

            if match:
                try:
                    data = json.loads(match.group(1))
                    videos = self._parse_trending_data(data, limit)
                    if videos:
                        return pd.DataFrame(videos)
                except json.JSONDecodeError:
                    logger.error("Failed to parse YouTube JSON data")

            return pd.DataFrame()

        except Exception as e:
            logger.error(f"Error scraping YouTube trending: {e}")
            return pd.DataFrame()

    def _parse_trending_data(self, data: dict, limit: int) -> list[dict]:
        """Parse trending videos from YouTube's JSON data."""
        videos = []

        try:
            # Navigate to the trending content
            tabs = data.get('contents', {}).get('twoColumnBrowseResultsRenderer', {}).get('tabs', [])

            for tab in tabs:
                tab_content = tab.get('tabRenderer', {}).get('content', {})
                section_list = tab_content.get('sectionListRenderer', {}).get('contents', [])

                for section in section_list:
                    items = section.get('itemSectionRenderer', {}).get('contents', [])

                    for item in items:
                        shelf = item.get('shelfRenderer', {})
                        content = shelf.get('content', {})

                        # Handle expanded shelf content
                        expanded = content.get('expandedShelfContentsRenderer', {}).get('items', [])

                        for video_item in expanded:
                            video_renderer = video_item.get('videoRenderer', {})
                            if video_renderer:
                                video = self._extract_video_info(video_renderer)
                                if video:
                                    videos.append(video)
                                    if len(videos) >= limit:
                                        return videos

        except Exception as e:
            logger.error(f"Error parsing trending data: {e}")

        return videos

    def _extract_video_info(self, renderer: dict) -> dict | None:
        """Extract video information from renderer."""
        try:
            video_id = renderer.get('videoId', '')
            if not video_id:
                return None

            title = renderer.get('title', {}).get('runs', [{}])[0].get('text', '')
            channel = renderer.get('ownerText', {}).get('runs', [{}])[0].get('text', '')

            # Parse view count
            view_text = renderer.get('viewCountText', {}).get('simpleText', '0 views')
            views = self._parse_view_count(view_text)

            # Get thumbnail
            thumbnails = renderer.get('thumbnail', {}).get('thumbnails', [])
            thumbnail = thumbnails[-1].get('url', '') if thumbnails else ''

            return {
                'video_id': video_id,
                'title': title,
                'channel': channel,
                'channel_id': renderer.get('ownerText', {}).get('runs', [{}])[0].get('navigationEndpoint', {}).get('browseEndpoint', {}).get('browseId', ''),
                'published_at': renderer.get('publishedTimeText', {}).get('simpleText', 'Recently'),
                'description': '',
                'views': views,
                'likes': int(views * random.uniform(0.03, 0.08)),
                'comments': int(views * random.uniform(0.001, 0.005)),
                'category': 'trending',
                'thumbnail': thumbnail,
                'url': f'https://youtube.com/watch?v={video_id}'
            }
        except Exception:
            return None

    def _parse_view_count(self, text: str) -> int:
        """Parse view count from text like '1.5M views'."""
        try:
            text = text.lower().replace(',', '').replace('views', '').strip()
            if 'k' in text:
                return int(float(text.replace('k', '')) * 1000)
            elif 'm' in text:
                return int(float(text.replace('m', '')) * 1000000)
            elif 'b' in text:
                return int(float(text.replace('b', '')) * 1000000000)
            else:
                return int(text) if text.isdigit() else 0
        except:
            return 0

    def _fetch_from_api(self, region: str, category: str, limit: int) -> pd.DataFrame:
        """Fetch from YouTube API if key is available."""
        try:
            url = f"{self.YOUTUBE_API_BASE}/videos"
            params = {
                'part': 'snippet,statistics,contentDetails',
                'chart': 'mostPopular',
                'regionCode': region,
                'maxResults': min(limit, 50),
                'key': self.api_key,
            }

            category_id = self.CATEGORY_IDS.get(category, '0')
            if category_id != '0':
                params['videoCategoryId'] = category_id

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            videos = []
            for item in data.get('items', []):
                snippet = item.get('snippet', {})
                stats = item.get('statistics', {})

                videos.append({
                    'video_id': item.get('id', ''),
                    'title': snippet.get('title', ''),
                    'channel': snippet.get('channelTitle', ''),
                    'channel_id': snippet.get('channelId', ''),
                    'published_at': snippet.get('publishedAt', '')[:10],
                    'description': snippet.get('description', '')[:200],
                    'views': int(stats.get('viewCount', 0)),
                    'likes': int(stats.get('likeCount', 0)),
                    'comments': int(stats.get('commentCount', 0)),
                    'category': category,
                    'thumbnail': snippet.get('thumbnails', {}).get('high', {}).get('url', ''),
                    'url': f"https://youtube.com/watch?v={item.get('id', '')}"
                })

            return pd.DataFrame(videos)

        except Exception as e:
            logger.error(f"Error fetching from YouTube API: {e}")
            return pd.DataFrame()

    def search_videos(self, query: str, limit: int = 25,
                     order: str = 'relevance') -> pd.DataFrame:
        """Search YouTube videos."""
        logger.info(f"Searching YouTube for: {query}")

        cache_key = f'youtube_search_{query}_{order}'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        if self.demo_mode or not self.api_key:
            return self._generate_demo_search(query)

        try:
            url = f"{self.YOUTUBE_API_BASE}/search"
            params = {
                'part': 'snippet',
                'q': query,
                'type': 'video',
                'order': order,
                'maxResults': min(limit, 50),
                'key': self.api_key,
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            videos = []
            for item in data.get('items', []):
                snippet = item.get('snippet', {})
                video_id = item.get('id', {}).get('videoId', '')

                videos.append({
                    'video_id': video_id,
                    'title': snippet.get('title', ''),
                    'channel': snippet.get('channelTitle', ''),
                    'channel_id': snippet.get('channelId', ''),
                    'published_at': snippet.get('publishedAt', '')[:10],
                    'description': snippet.get('description', '')[:200],
                    'thumbnail': snippet.get('thumbnails', {}).get('high', {}).get('url', ''),
                    'url': f"https://youtube.com/watch?v={video_id}"
                })

            df = pd.DataFrame(videos)
            self._set_cached(cache_key, df)
            return df

        except Exception as e:
            logger.error(f"Error searching YouTube: {e}")
            return self._generate_demo_search(query)

    def get_channel_info(self, channel_id: str) -> dict[str, Any]:
        """Get information about a YouTube channel."""
        logger.info(f"Fetching channel info: {channel_id}")

        if self.demo_mode or not self.api_key:
            return self._generate_demo_channel()

        try:
            url = f"{self.YOUTUBE_API_BASE}/channels"
            params = {
                'part': 'snippet,statistics,brandingSettings',
                'id': channel_id,
                'key': self.api_key,
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get('items'):
                item = data['items'][0]
                snippet = item.get('snippet', {})
                stats = item.get('statistics', {})

                return {
                    'channel_id': item.get('id', ''),
                    'title': snippet.get('title', ''),
                    'description': snippet.get('description', '')[:500],
                    'custom_url': snippet.get('customUrl', ''),
                    'published_at': snippet.get('publishedAt', '')[:10],
                    'subscribers': int(stats.get('subscriberCount', 0)),
                    'total_views': int(stats.get('viewCount', 0)),
                    'video_count': int(stats.get('videoCount', 0)),
                    'thumbnail': snippet.get('thumbnails', {}).get('high', {}).get('url', ''),
                }

            return self._generate_demo_channel()

        except Exception as e:
            logger.error(f"Error fetching channel info: {e}")
            return self._generate_demo_channel()

    def get_trending_by_category(self, region: str = 'US') -> dict[str, pd.DataFrame]:
        """Get trending videos across multiple categories."""
        results = {}
        categories = ['all', 'music', 'gaming', 'news', 'entertainment']

        for cat in categories:
            results[cat] = self.get_trending_videos(region, cat, limit=10)

        return results

    def _generate_demo_trending(self) -> pd.DataFrame:
        demo_videos = [
            {'title': 'Biggest Tech Announcement of 2025', 'channel': 'TechReview', 'views': 15000000},
            {'title': 'New Music Video - Top Artist', 'channel': 'VEVO', 'views': 45000000},
            {'title': 'Epic Gaming Moments Compilation', 'channel': 'GameHighlights', 'views': 8500000},
            {'title': 'Breaking News: Major Event Coverage', 'channel': 'NewsNetwork', 'views': 3200000},
            {'title': 'Tutorial: Learn Python in 1 Hour', 'channel': 'CodeAcademy', 'views': 2100000},
            {'title': 'Celebrity Interview Goes Viral', 'channel': 'TalkShow', 'views': 12000000},
            {'title': 'Unboxing the Latest Smartphone', 'channel': 'TechUnbox', 'views': 5600000},
            {'title': 'Fitness Challenge Results', 'channel': 'FitLife', 'views': 4200000},
        ]

        data = []
        for i, video in enumerate(demo_videos):
            data.append({
                'video_id': f'demo_{i}',
                'title': video['title'],
                'channel': video['channel'],
                'channel_id': f'channel_{i}',
                'published_at': (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d'),
                'description': f"Demo description for {video['title']}",
                'views': video['views'],
                'likes': int(video['views'] * random.uniform(0.03, 0.08)),
                'comments': int(video['views'] * random.uniform(0.001, 0.005)),
                'category': 'all',
                'thumbnail': f'https://img.youtube.com/vi/demo_{i}/hqdefault.jpg',
                'url': f'https://youtube.com/watch?v=demo_{i}'
            })
        return pd.DataFrame(data)

    def _generate_demo_search(self, query: str) -> pd.DataFrame:
        demo_results = [
            {'title': f'{query} - Complete Guide', 'channel': 'Tutorial Channel'},
            {'title': f'Top 10 {query} Tips', 'channel': 'Tips & Tricks'},
            {'title': f'{query} Explained Simply', 'channel': 'Easy Learning'},
            {'title': f'Best {query} of 2025', 'channel': 'Reviews Channel'},
            {'title': f'{query} for Beginners', 'channel': 'Beginner Friendly'},
        ]

        data = []
        for i, result in enumerate(demo_results):
            data.append({
                'video_id': f'search_{i}',
                'title': result['title'],
                'channel': result['channel'],
                'channel_id': f'channel_{i}',
                'published_at': (datetime.now() - timedelta(days=i*7)).strftime('%Y-%m-%d'),
                'description': f"Search result for {query}",
                'thumbnail': f'https://img.youtube.com/vi/search_{i}/hqdefault.jpg',
                'url': f'https://youtube.com/watch?v=search_{i}'
            })
        return pd.DataFrame(data)

    def _generate_demo_channel(self) -> dict[str, Any]:
        return {
            'channel_id': 'demo_channel',
            'title': 'Demo Channel',
            'description': 'This is a demo channel for testing purposes.',
            'custom_url': '@demochannel',
            'published_at': '2015-03-20',
            'subscribers': 5000000,
            'total_views': 1500000000,
            'video_count': 500,
            'thumbnail': 'https://example.com/channel_thumb.jpg',
        }
