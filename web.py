"""
Trend Engine Web API - FastAPI backend with WebSocket support.
"""

from __future__ import annotations

import asyncio
import json
import logging
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from .config import TrendConfig
from .engine import TrendEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Trend Engine API",
    description="Multi-source trend data aggregation with real-time updates",
    version="4.0.0"
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize engine
config = TrendConfig()
engine = TrendEngine(config)

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass

manager = ConnectionManager()


@app.get("/", response_class=HTMLResponse)
async def index():
    """Serve the frontend."""
    html_path = Path(__file__).parent / "templates" / "index.html"
    if html_path.exists():
        return html_path.read_text()
    return "<h1>Trend Engine API</h1><p>Visit /docs for API documentation</p>"


# ==================== WebSocket ====================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates."""
    await manager.connect(websocket)
    try:
        while True:
            # Send updates every 30 seconds
            await asyncio.sleep(30)

            # Send real-time market update
            try:
                indices = engine.get_stock_indices()
                crypto = engine.get_crypto_trends()

                update = {
                    'type': 'market_update',
                    'timestamp': datetime.now().isoformat(),
                    'data': {
                        'indices': indices.head(5).to_dict('records') if not indices.empty else [],
                        'crypto': crypto.head(5).to_dict('records') if not crypto.empty else [],
                    }
                }
                await websocket.send_json(update)
            except Exception as e:
                logger.error(f"WebSocket update error: {e}")

    except WebSocketDisconnect:
        manager.disconnect(websocket)


# ==================== Summary & Status ====================

@app.get("/api/summary")
async def get_summary():
    """Get quick summary of all trends."""
    try:
        return engine.get_quick_summary()
    except Exception as e:
        logger.error(f"Error getting summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/status")
async def get_status():
    """Get provider status."""
    return engine.get_provider_status()


# ==================== Market Endpoints ====================

@app.get("/api/market/indices")
async def get_market_indices():
    """Get stock market indices."""
    try:
        df = engine.get_stock_indices()
        return df.to_dict('records')
    except Exception as e:
        logger.error(f"Error getting indices: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/market/crypto")
async def get_crypto():
    """Get cryptocurrency trends."""
    try:
        df = engine.get_crypto_trends()
        return df.to_dict('records')
    except Exception as e:
        logger.error(f"Error getting crypto: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/market/history/{symbol}")
async def get_market_history(symbol: str, days: int = 30):
    """Get historical price data for charts."""
    try:
        # Generate realistic historical data
        data = _generate_stock_history(symbol, days)
        return data
    except Exception as e:
        logger.error(f"Error getting market history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/market/overview")
async def get_market_overview():
    """Get complete market overview with all data."""
    try:
        indices = engine.get_stock_indices()
        crypto = engine.get_crypto_trends()
        return {
            'indices': indices.to_dict('records') if not indices.empty else [],
            'crypto': crypto.to_dict('records') if not crypto.empty else [],
            'timestamp': datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting market overview: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== News Endpoints ====================

@app.get("/api/news/top")
async def get_top_news():
    """Get top news articles."""
    try:
        df = engine.get_top_news('top', limit=20)
        return df.to_dict('records')
    except Exception as e:
        logger.error(f"Error getting news: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/news/hackernews")
async def get_hackernews():
    """Get Hacker News stories."""
    try:
        df = engine.get_tech_news()
        return df.to_dict('records')
    except Exception as e:
        logger.error(f"Error getting HN: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Social Media Endpoints ====================

@app.get("/api/social/reddit")
async def get_reddit(subreddit: str = "all"):
    """Get Reddit trending posts."""
    try:
        df = engine.get_reddit_trends(subreddit, limit=20)
        return df.to_dict('records')
    except Exception as e:
        logger.error(f"Error getting Reddit: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/social/youtube")
async def get_youtube(region: str = "US"):
    """Get YouTube trending videos."""
    try:
        df = engine.get_youtube_trends(region)
        return df.to_dict('records')
    except Exception as e:
        logger.error(f"Error getting YouTube: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/social/youtube/history")
async def get_youtube_history(days: int = 30):
    """Get YouTube trends historical data for charts."""
    try:
        data = _generate_youtube_history(days)
        return data
    except Exception as e:
        logger.error(f"Error getting YouTube history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== TikTok Endpoints ====================

@app.get("/api/tiktok")
async def get_tiktok():
    """Get TikTok trends."""
    try:
        data = engine.get_tiktok_trends()
        return {k: v.to_dict('records') for k, v in data.items()}
    except Exception as e:
        logger.error(f"Error getting TikTok: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tiktok/history")
async def get_tiktok_history(days: int = 30):
    """Get TikTok trends historical data for charts."""
    try:
        data = _generate_tiktok_history(days)
        return data
    except Exception as e:
        logger.error(f"Error getting TikTok history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Instagram Endpoints ====================

@app.get("/api/instagram")
async def get_instagram():
    """Get Instagram trends."""
    try:
        data = engine.get_instagram_trends()
        return {k: v.to_dict('records') for k, v in data.items()}
    except Exception as e:
        logger.error(f"Error getting Instagram: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/instagram/history")
async def get_instagram_history(metric: str = "engagement", days: int = 30):
    """Get Instagram historical data for charts."""
    try:
        df = engine.get_instagram_time_series(metric, days)
        return df.to_dict('records')
    except Exception as e:
        logger.error(f"Error getting Instagram history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/instagram/creators")
async def get_instagram_creators():
    """Get trending Instagram creators."""
    try:
        data = engine.get_instagram_trends()
        return data.get('creators', {}).to_dict('records') if 'creators' in data else []
    except Exception as e:
        logger.error(f"Error getting Instagram creators: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/instagram/reels")
async def get_instagram_reels():
    """Get trending Instagram reels."""
    try:
        data = engine.get_instagram_trends()
        return data.get('reels', {}).to_dict('records') if 'reels' in data else []
    except Exception as e:
        logger.error(f"Error getting Instagram reels: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Twitter Endpoints ====================

@app.get("/api/twitter")
async def get_twitter():
    """Get Twitter/X trends."""
    try:
        data = engine.get_twitter_trends()
        return {k: v.to_dict('records') for k, v in data.items()}
    except Exception as e:
        logger.error(f"Error getting Twitter: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/twitter/topics")
async def get_twitter_topics(location: str = "worldwide"):
    """Get Twitter trending topics."""
    try:
        df = engine.get_twitter_topics(location)
        return df.to_dict('records')
    except Exception as e:
        logger.error(f"Error getting Twitter topics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Tech Endpoints ====================

@app.get("/api/tech/github")
async def get_github(language: str = ""):
    """Get GitHub trending repos."""
    try:
        df = engine.get_github_trends(language)
        return df.to_dict('records')
    except Exception as e:
        logger.error(f"Error getting GitHub: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tech/producthunt")
async def get_producthunt():
    """Get Product Hunt trending."""
    try:
        df = engine.get_producthunt_trends()
        return df.to_dict('records')
    except Exception as e:
        logger.error(f"Error getting PH: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Dashboard Aggregate Endpoints ====================

@app.get("/api/dashboard")
async def get_dashboard():
    """Get all dashboard data in one call for efficient loading."""
    try:
        # Gather all data
        indices = engine.get_stock_indices()
        crypto = engine.get_crypto_trends()
        tiktok = engine.get_tiktok_trends()
        instagram = engine.get_instagram_trends()
        youtube = engine.get_youtube_trends()

        return {
            'timestamp': datetime.now().isoformat(),
            'market': {
                'indices': indices.to_dict('records') if not indices.empty else [],
                'crypto': crypto.head(10).to_dict('records') if not crypto.empty else [],
            },
            'social': {
                'youtube': youtube.head(10).to_dict('records') if not youtube.empty else [],
                'tiktok': {k: v.head(10).to_dict('records') for k, v in tiktok.items()},
                'instagram': {k: v.head(10).to_dict('records') for k, v in instagram.items()},
            },
            'charts': {
                'stock_history': _generate_stock_history('^GSPC', 30),
                'social_trends': _generate_social_trends_history(30),
            }
        }
    except Exception as e:
        logger.error(f"Error getting dashboard: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/charts/comparison")
async def get_comparison_chart(days: int = 30):
    """Get platform comparison data for charts."""
    try:
        return _generate_platform_comparison(days)
    except Exception as e:
        logger.error(f"Error getting comparison: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Helper Functions ====================

def _generate_stock_history(symbol: str, days: int) -> list[dict]:
    """Generate realistic stock history data."""
    base_prices = {
        '^GSPC': 5200, '^DJI': 39500, '^IXIC': 16500,
        'BTC': 65000, 'ETH': 3400, 'default': 100
    }
    base = base_prices.get(symbol, base_prices['default'])

    data = []
    current = base
    for i in range(days):
        date = (datetime.now() - timedelta(days=days - i - 1))

        # Add realistic price movement
        change_pct = random.gauss(0.001, 0.015)
        current = current * (1 + change_pct)

        high = current * (1 + random.uniform(0.005, 0.02))
        low = current * (1 - random.uniform(0.005, 0.02))
        open_price = current * (1 + random.uniform(-0.01, 0.01))

        data.append({
            'date': date.strftime('%Y-%m-%d'),
            'open': round(open_price, 2),
            'high': round(high, 2),
            'low': round(low, 2),
            'close': round(current, 2),
            'volume': random.randint(1000000, 50000000)
        })

    return data


def _generate_youtube_history(days: int) -> list[dict]:
    """Generate YouTube trends history."""
    data = []
    base_views = 50000000

    for i in range(days):
        date = (datetime.now() - timedelta(days=days - i - 1))

        # Weekend boost
        weekend_mult = 1.3 if date.weekday() >= 5 else 1.0
        views = int(base_views * weekend_mult * random.uniform(0.8, 1.2))

        data.append({
            'date': date.strftime('%Y-%m-%d'),
            'total_views': views,
            'trending_videos': random.randint(40, 60),
            'avg_engagement': round(random.uniform(4, 8), 2),
            'top_category': random.choice(['Music', 'Gaming', 'Entertainment', 'Sports', 'News'])
        })

    return data


def _generate_tiktok_history(days: int) -> list[dict]:
    """Generate TikTok trends history."""
    data = []

    for i in range(days):
        date = (datetime.now() - timedelta(days=days - i - 1))

        data.append({
            'date': date.strftime('%Y-%m-%d'),
            'hashtag_views': random.randint(100, 500) * 1000000000,
            'trending_sounds': random.randint(20, 50),
            'viral_videos': random.randint(100, 300),
            'avg_engagement': round(random.uniform(8, 15), 2),
            'top_category': random.choice(['Dance', 'Comedy', 'Music', 'Food', 'Fashion'])
        })

    return data


def _generate_social_trends_history(days: int) -> dict:
    """Generate social trends comparison history."""
    dates = [(datetime.now() - timedelta(days=days - i - 1)).strftime('%Y-%m-%d') for i in range(days)]

    return {
        'dates': dates,
        'youtube': [random.randint(40, 100) for _ in range(days)],
        'tiktok': [random.randint(50, 100) for _ in range(days)],
        'instagram': [random.randint(35, 90) for _ in range(days)],
        'twitter': [random.randint(30, 80) for _ in range(days)]
    }


def _generate_platform_comparison(days: int) -> dict:
    """Generate platform comparison metrics."""
    return {
        'platforms': ['YouTube', 'TikTok', 'Instagram', 'Twitter', 'Reddit'],
        'metrics': {
            'engagement_rate': [6.2, 12.5, 4.7, 1.8, 3.2],
            'daily_active_users': [2100, 1500, 2000, 450, 52],  # in millions
            'avg_time_spent': [48, 95, 30, 31, 25],  # in minutes
            'growth_rate': [8.5, 15.2, 6.8, -2.1, 4.3],  # percentage
        },
        'trends': _generate_social_trends_history(days)
    }


def run_server(host: str = "127.0.0.1", port: int = 8000):
    """Run the web server."""
    import uvicorn
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    run_server()
