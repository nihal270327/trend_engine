"""
Base provider with common functionality.
"""

from __future__ import annotations

import logging
from typing import Any

from ..config import CacheEntry

logger = logging.getLogger(__name__)


class BaseProvider:
    """Base class for all data providers."""

    def __init__(self, demo_mode: bool = False):
        self.demo_mode = demo_mode
        self._cache: dict[str, CacheEntry] = {}

    def _get_cached(self, key: str, ttl: int = 300) -> Any | None:
        """Get cached data if not expired."""
        if key in self._cache:
            entry = self._cache[key]
            if not entry.is_expired(ttl):
                return entry.data
            del self._cache[key]
        return None

    def _set_cached(self, key: str, data: Any) -> None:
        """Set cached data."""
        self._cache[key] = CacheEntry(data=data)
