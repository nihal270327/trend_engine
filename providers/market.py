"""
Market Trends Provider - Stocks and Crypto data.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

import pandas as pd
import requests

from .base import BaseProvider

logger = logging.getLogger(__name__)

# Optional imports
try:
    import yfinance as yf
    YFINANCE_AVAILABLE = True
except ImportError:
    YFINANCE_AVAILABLE = False


class MarketTrends(BaseProvider):
    """Fetch market trends from Yahoo Finance and CoinGecko."""

    INDICES = {
        'S&P 500': '^GSPC', 'Dow Jones': '^DJI', 'NASDAQ': '^IXIC',
        'Russell 2000': '^RUT', 'VIX': '^VIX', 'FTSE 100': '^FTSE',
        'DAX': '^GDAXI', 'Nikkei 225': '^N225'
    }

    POPULAR_STOCKS = [
        'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'META', 'TSLA', 'BRK-B',
        'JPM', 'V', 'UNH', 'MA', 'HD', 'PG', 'JNJ', 'BAC', 'XOM', 'DIS'
    ]

    COINGECKO_BASE = "https://api.coingecko.com/api/v3"

    def get_market_indices(self) -> pd.DataFrame:
        """Get major market indices performance."""
        logger.info("Fetching market indices...")

        cached = self._get_cached('indices')
        if cached is not None:
            return cached

        if self.demo_mode or not YFINANCE_AVAILABLE:
            return self._generate_demo_indices()

        try:
            data = []
            for name, symbol in self.INDICES.items():
                try:
                    ticker = yf.Ticker(symbol)
                    hist = ticker.history(period='5d')
                    if not hist.empty:
                        current = hist['Close'].iloc[-1]
                        prev = hist['Close'].iloc[-2] if len(hist) > 1 else current
                        change = ((current - prev) / prev) * 100
                        data.append({
                            'name': name, 'symbol': symbol,
                            'price': round(current, 2),
                            'change_pct': round(change, 2),
                            'direction': 'up' if change > 0 else 'down'
                        })
                except Exception as e:
                    logger.debug(f"Error fetching {symbol}: {e}")

            df = pd.DataFrame(data)
            self._set_cached('indices', df)
            return df

        except Exception as e:
            logger.error(f"Error fetching indices: {e}")
            return self._generate_demo_indices()

    def get_top_gainers_losers(self, limit: int = 10) -> dict[str, pd.DataFrame]:
        """Get top gaining and losing stocks."""
        logger.info("Fetching top gainers and losers...")

        cached = self._get_cached('gainers_losers')
        if cached is not None:
            return cached

        if self.demo_mode or not YFINANCE_AVAILABLE:
            return self._generate_demo_gainers_losers()

        try:
            data = []
            for symbol in self.POPULAR_STOCKS:
                try:
                    ticker = yf.Ticker(symbol)
                    hist = ticker.history(period='2d')
                    if not hist.empty and len(hist) >= 2:
                        current = hist['Close'].iloc[-1]
                        prev = hist['Close'].iloc[-2]
                        change = ((current - prev) / prev) * 100
                        info = ticker.info
                        data.append({
                            'symbol': symbol,
                            'name': info.get('shortName', symbol),
                            'price': round(current, 2),
                            'change_pct': round(change, 2),
                            'volume': hist['Volume'].iloc[-1]
                        })
                except Exception:
                    pass

            df = pd.DataFrame(data)
            if not df.empty:
                df_sorted = df.sort_values('change_pct', ascending=False)
                result = {
                    'gainers': df_sorted.head(limit),
                    'losers': df_sorted.tail(limit).iloc[::-1]
                }
                self._set_cached('gainers_losers', result)
                return result

        except Exception as e:
            logger.error(f"Error fetching gainers/losers: {e}")

        return self._generate_demo_gainers_losers()

    def get_trending_crypto(self, limit: int = 20) -> pd.DataFrame:
        """Get trending cryptocurrencies from CoinGecko."""
        logger.info("Fetching trending crypto...")

        cached = self._get_cached('crypto')
        if cached is not None:
            return cached

        if self.demo_mode:
            return self._generate_demo_crypto()

        try:
            url = f"{self.COINGECKO_BASE}/coins/markets"
            params = {
                'vs_currency': 'usd', 'order': 'market_cap_desc',
                'per_page': limit, 'page': 1, 'sparkline': False,
                'price_change_percentage': '24h,7d'
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            coins = response.json()

            data = []
            for coin in coins:
                data.append({
                    'rank': coin.get('market_cap_rank', 0),
                    'name': coin.get('name', ''),
                    'symbol': coin.get('symbol', '').upper(),
                    'price': coin.get('current_price', 0),
                    'change_24h': round(coin.get('price_change_percentage_24h', 0) or 0, 2),
                    'change_7d': round(coin.get('price_change_percentage_7d_in_currency', 0) or 0, 2),
                    'market_cap': coin.get('market_cap', 0),
                    'volume_24h': coin.get('total_volume', 0)
                })

            df = pd.DataFrame(data)
            self._set_cached('crypto', df)
            return df

        except Exception as e:
            logger.error(f"Error fetching crypto: {e}")
            return self._generate_demo_crypto()

    def get_crypto_trending(self) -> pd.DataFrame:
        """Get trending searches on CoinGecko."""
        logger.info("Fetching crypto trending searches...")

        if self.demo_mode:
            return self._generate_demo_crypto_trending()

        try:
            url = f"{self.COINGECKO_BASE}/search/trending"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            coins = []
            for item in data.get('coins', []):
                coin = item.get('item', {})
                coins.append({
                    'rank': coin.get('market_cap_rank', 0),
                    'name': coin.get('name', ''),
                    'symbol': coin.get('symbol', '').upper(),
                    'score': coin.get('score', 0)
                })

            return pd.DataFrame(coins)

        except Exception as e:
            logger.error(f"Error fetching trending crypto: {e}")
            return self._generate_demo_crypto_trending()

    def _generate_demo_indices(self) -> pd.DataFrame:
        return pd.DataFrame([
            {'name': 'S&P 500', 'symbol': '^GSPC', 'price': 5234.18, 'change_pct': 0.82, 'direction': 'up'},
            {'name': 'Dow Jones', 'symbol': '^DJI', 'price': 39872.99, 'change_pct': 0.56, 'direction': 'up'},
            {'name': 'NASDAQ', 'symbol': '^IXIC', 'price': 16832.62, 'change_pct': 1.24, 'direction': 'up'},
            {'name': 'Russell 2000', 'symbol': '^RUT', 'price': 2124.55, 'change_pct': -0.32, 'direction': 'down'},
            {'name': 'VIX', 'symbol': '^VIX', 'price': 14.23, 'change_pct': -2.15, 'direction': 'down'},
        ])

    def _generate_demo_gainers_losers(self) -> dict[str, pd.DataFrame]:
        gainers = pd.DataFrame([
            {'symbol': 'NVDA', 'name': 'NVIDIA Corp', 'price': 875.32, 'change_pct': 5.23, 'volume': 45000000},
            {'symbol': 'META', 'name': 'Meta Platforms', 'price': 512.45, 'change_pct': 4.12, 'volume': 22000000},
            {'symbol': 'TSLA', 'name': 'Tesla Inc', 'price': 245.67, 'change_pct': 3.45, 'volume': 35000000},
        ])
        losers = pd.DataFrame([
            {'symbol': 'BA', 'name': 'Boeing Co', 'price': 178.45, 'change_pct': -3.21, 'volume': 12000000},
            {'symbol': 'DIS', 'name': 'Walt Disney', 'price': 112.34, 'change_pct': -2.45, 'volume': 15000000},
        ])
        return {'gainers': gainers, 'losers': losers}

    def _generate_demo_crypto(self) -> pd.DataFrame:
        return pd.DataFrame([
            {'rank': 1, 'name': 'Bitcoin', 'symbol': 'BTC', 'price': 67234.56, 'change_24h': 2.34, 'change_7d': 5.67, 'market_cap': 1320000000000, 'volume_24h': 28000000000},
            {'rank': 2, 'name': 'Ethereum', 'symbol': 'ETH', 'price': 3456.78, 'change_24h': 1.89, 'change_7d': 4.23, 'market_cap': 415000000000, 'volume_24h': 15000000000},
            {'rank': 3, 'name': 'Solana', 'symbol': 'SOL', 'price': 145.67, 'change_24h': 4.56, 'change_7d': 12.34, 'market_cap': 65000000000, 'volume_24h': 3500000000},
        ])

    def _generate_demo_crypto_trending(self) -> pd.DataFrame:
        return pd.DataFrame([
            {'rank': 1, 'name': 'Pepe', 'symbol': 'PEPE', 'score': 0},
            {'rank': 2, 'name': 'Bonk', 'symbol': 'BONK', 'score': 1},
            {'rank': 3, 'name': 'Render', 'symbol': 'RNDR', 'score': 2},
        ])
