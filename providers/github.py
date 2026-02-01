"""
GitHub Trends Provider - Trending repositories and developers.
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


class GitHubTrends(BaseProvider):
    """Fetch trending data from GitHub."""

    GITHUB_API_BASE = "https://api.github.com"

    LANGUAGES = [
        'python', 'javascript', 'typescript', 'rust', 'go', 'java',
        'c++', 'c#', 'ruby', 'php', 'swift', 'kotlin'
    ]

    TIME_RANGES = ['daily', 'weekly', 'monthly']

    def __init__(self, demo_mode: bool = False, token: str = ""):
        super().__init__(demo_mode)
        self.token = token

    def _get_headers(self) -> dict[str, str]:
        """Get headers for GitHub API requests."""
        headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'TrendEngine/4.0'
        }
        if self.token:
            headers['Authorization'] = f'token {self.token}'
        return headers

    def get_trending_repos(self, language: str = '',
                          since: str = 'daily', limit: int = 25) -> pd.DataFrame:
        """Fetch trending repositories from GitHub."""
        logger.info(f"Fetching GitHub trending repos ({language or 'all'}, {since})...")

        cache_key = f'github_trending_{language}_{since}'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        if self.demo_mode:
            return self._generate_demo_repos(language)

        try:
            # Calculate date range based on 'since'
            if since == 'daily':
                date_from = datetime.now() - timedelta(days=1)
            elif since == 'weekly':
                date_from = datetime.now() - timedelta(weeks=1)
            else:
                date_from = datetime.now() - timedelta(days=30)

            date_str = date_from.strftime('%Y-%m-%d')

            url = f"{self.GITHUB_API_BASE}/search/repositories"
            query = f'created:>{date_str}'
            if language:
                query += f' language:{language}'

            params = {
                'q': query,
                'sort': 'stars',
                'order': 'desc',
                'per_page': min(limit, 100)
            }

            response = requests.get(url, params=params,
                                   headers=self._get_headers(), timeout=15)
            response.raise_for_status()
            data = response.json()

            repos = []
            for item in data.get('items', []):
                repos.append({
                    'name': item.get('name', ''),
                    'full_name': item.get('full_name', ''),
                    'description': (item.get('description', '') or '')[:200],
                    'url': item.get('html_url', ''),
                    'stars': item.get('stargazers_count', 0),
                    'forks': item.get('forks_count', 0),
                    'watchers': item.get('watchers_count', 0),
                    'language': item.get('language', ''),
                    'topics': item.get('topics', [])[:5],
                    'created_at': item.get('created_at', '')[:10],
                    'updated_at': item.get('updated_at', '')[:10],
                    'open_issues': item.get('open_issues_count', 0),
                    'license': (item.get('license') or {}).get('spdx_id', ''),
                    'owner': item.get('owner', {}).get('login', ''),
                    'owner_avatar': item.get('owner', {}).get('avatar_url', ''),
                })

            df = pd.DataFrame(repos)
            self._set_cached(cache_key, df)
            return df

        except Exception as e:
            logger.error(f"Error fetching GitHub trending: {e}")
            return self._generate_demo_repos(language)

    def get_repo_details(self, owner: str, repo: str) -> dict[str, Any]:
        """Get detailed information about a repository."""
        logger.info(f"Fetching repo details: {owner}/{repo}")

        if self.demo_mode:
            return self._generate_demo_repo_details(owner, repo)

        try:
            url = f"{self.GITHUB_API_BASE}/repos/{owner}/{repo}"
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            item = response.json()

            return {
                'name': item.get('name', ''),
                'full_name': item.get('full_name', ''),
                'description': item.get('description', ''),
                'url': item.get('html_url', ''),
                'homepage': item.get('homepage', ''),
                'stars': item.get('stargazers_count', 0),
                'forks': item.get('forks_count', 0),
                'watchers': item.get('watchers_count', 0),
                'language': item.get('language', ''),
                'topics': item.get('topics', []),
                'created_at': item.get('created_at', '')[:10],
                'updated_at': item.get('updated_at', '')[:10],
                'pushed_at': item.get('pushed_at', '')[:10],
                'open_issues': item.get('open_issues_count', 0),
                'license': (item.get('license') or {}).get('name', ''),
                'default_branch': item.get('default_branch', 'main'),
                'size': item.get('size', 0),
                'subscribers': item.get('subscribers_count', 0),
                'network_count': item.get('network_count', 0),
            }

        except Exception as e:
            logger.error(f"Error fetching repo details: {e}")
            return self._generate_demo_repo_details(owner, repo)

    def search_repos(self, query: str, language: str = '',
                    sort: str = 'stars', limit: int = 25) -> pd.DataFrame:
        """Search GitHub repositories."""
        logger.info(f"Searching GitHub repos: {query}")

        cache_key = f'github_search_{query}_{language}_{sort}'
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        if self.demo_mode:
            return self._generate_demo_repos(language)

        try:
            url = f"{self.GITHUB_API_BASE}/search/repositories"
            q = query
            if language:
                q += f' language:{language}'

            params = {
                'q': q,
                'sort': sort,
                'order': 'desc',
                'per_page': min(limit, 100)
            }

            response = requests.get(url, params=params,
                                   headers=self._get_headers(), timeout=15)
            response.raise_for_status()
            data = response.json()

            repos = []
            for item in data.get('items', []):
                repos.append({
                    'name': item.get('name', ''),
                    'full_name': item.get('full_name', ''),
                    'description': (item.get('description', '') or '')[:200],
                    'url': item.get('html_url', ''),
                    'stars': item.get('stargazers_count', 0),
                    'forks': item.get('forks_count', 0),
                    'language': item.get('language', ''),
                    'topics': item.get('topics', [])[:5],
                    'updated_at': item.get('updated_at', '')[:10],
                    'owner': item.get('owner', {}).get('login', ''),
                })

            df = pd.DataFrame(repos)
            self._set_cached(cache_key, df)
            return df

        except Exception as e:
            logger.error(f"Error searching GitHub: {e}")
            return self._generate_demo_repos(language)

    def get_trending_by_language(self, since: str = 'weekly') -> dict[str, pd.DataFrame]:
        """Get trending repos across multiple languages."""
        results = {}
        for lang in self.LANGUAGES[:6]:
            results[lang] = self.get_trending_repos(lang, since, limit=10)
        return results

    def get_user_info(self, username: str) -> dict[str, Any]:
        """Get information about a GitHub user."""
        logger.info(f"Fetching GitHub user: {username}")

        if self.demo_mode:
            return self._generate_demo_user(username)

        try:
            url = f"{self.GITHUB_API_BASE}/users/{username}"
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            user = response.json()

            return {
                'login': user.get('login', ''),
                'name': user.get('name', ''),
                'bio': user.get('bio', ''),
                'company': user.get('company', ''),
                'location': user.get('location', ''),
                'blog': user.get('blog', ''),
                'twitter': user.get('twitter_username', ''),
                'public_repos': user.get('public_repos', 0),
                'public_gists': user.get('public_gists', 0),
                'followers': user.get('followers', 0),
                'following': user.get('following', 0),
                'created_at': user.get('created_at', '')[:10],
                'avatar_url': user.get('avatar_url', ''),
                'html_url': user.get('html_url', ''),
            }

        except Exception as e:
            logger.error(f"Error fetching GitHub user: {e}")
            return self._generate_demo_user(username)

    def _generate_demo_repos(self, language: str) -> pd.DataFrame:
        demo_repos = [
            {'name': 'awesome-ai', 'desc': 'Curated list of AI resources', 'stars': 45000, 'lang': 'Python'},
            {'name': 'next-framework', 'desc': 'Next generation web framework', 'stars': 32000, 'lang': 'TypeScript'},
            {'name': 'fast-api-template', 'desc': 'Production-ready API template', 'stars': 18000, 'lang': 'Python'},
            {'name': 'rust-tools', 'desc': 'Essential Rust development tools', 'stars': 12000, 'lang': 'Rust'},
            {'name': 'ml-tutorials', 'desc': 'Machine learning tutorials', 'stars': 8500, 'lang': 'Jupyter Notebook'},
            {'name': 'go-microservices', 'desc': 'Microservices in Go', 'stars': 6200, 'lang': 'Go'},
            {'name': 'react-components', 'desc': 'Reusable React components', 'stars': 5100, 'lang': 'JavaScript'},
            {'name': 'devops-scripts', 'desc': 'DevOps automation scripts', 'stars': 3400, 'lang': 'Shell'},
        ]

        data = []
        for i, repo in enumerate(demo_repos):
            if language and repo['lang'].lower() != language.lower():
                continue
            data.append({
                'name': repo['name'],
                'full_name': f'demo-org/{repo["name"]}',
                'description': repo['desc'],
                'url': f'https://github.com/demo-org/{repo["name"]}',
                'stars': repo['stars'],
                'forks': int(repo['stars'] * random.uniform(0.05, 0.15)),
                'watchers': int(repo['stars'] * random.uniform(0.01, 0.05)),
                'language': repo['lang'],
                'topics': ['demo', 'trending', repo['lang'].lower()],
                'created_at': (datetime.now() - timedelta(days=random.randint(1, 30))).strftime('%Y-%m-%d'),
                'updated_at': datetime.now().strftime('%Y-%m-%d'),
                'open_issues': random.randint(10, 200),
                'license': random.choice(['MIT', 'Apache-2.0', 'GPL-3.0', '']),
                'owner': 'demo-org',
                'owner_avatar': 'https://avatars.githubusercontent.com/u/0',
            })

        return pd.DataFrame(data) if data else pd.DataFrame(demo_repos[:5])

    def _generate_demo_repo_details(self, owner: str, repo: str) -> dict[str, Any]:
        return {
            'name': repo,
            'full_name': f'{owner}/{repo}',
            'description': f'Demo repository: {repo}',
            'url': f'https://github.com/{owner}/{repo}',
            'homepage': '',
            'stars': random.randint(1000, 50000),
            'forks': random.randint(100, 5000),
            'watchers': random.randint(50, 2000),
            'language': 'Python',
            'topics': ['demo', 'example'],
            'created_at': '2023-01-15',
            'updated_at': datetime.now().strftime('%Y-%m-%d'),
            'pushed_at': datetime.now().strftime('%Y-%m-%d'),
            'open_issues': random.randint(10, 100),
            'license': 'MIT',
            'default_branch': 'main',
            'size': random.randint(1000, 100000),
            'subscribers': random.randint(10, 500),
            'network_count': random.randint(100, 5000),
        }

    def _generate_demo_user(self, username: str) -> dict[str, Any]:
        return {
            'login': username,
            'name': f'{username.title()} Developer',
            'bio': 'Passionate developer and open source contributor',
            'company': 'Tech Company',
            'location': 'San Francisco, CA',
            'blog': f'https://{username}.dev',
            'twitter': username,
            'public_repos': random.randint(20, 200),
            'public_gists': random.randint(5, 50),
            'followers': random.randint(100, 10000),
            'following': random.randint(50, 500),
            'created_at': '2015-06-20',
            'avatar_url': f'https://avatars.githubusercontent.com/u/{random.randint(1, 1000000)}',
            'html_url': f'https://github.com/{username}',
        }
